from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from .models import Task, TaskCategory, TaskList
from .forms import LoginForm, TaskForm, RegisterForm
from .celery_tasks import notify_create_task


# Create your views here.
class HomeView(View):
    def get(self, request):
        return render(request, "home.html")

class TaskListView(LoginRequiredMixin, View):
    def get(self, request):
        list_name = request.GET.get("list_name", "")
        task_title = request.GET.get("task_title", "")

        # task_lists = TaskList.objects.filter(user=request.user).prefetch_related("tasks")
        tasks = Task.objects.filter(task_list__user=request.user).select_related("task_list").prefetch_related("task_categories__category")
        
        if list_name:
            tasks = tasks.filter(task_list__name__icontains=list_name)

        if task_title:
            # Vai buscar na relação reversa (tasks) todas as tasks que contém, no título, o título digitado na pesquisa.
            tasks = tasks.filter(title__icontains=task_title)
        # Segunda forma de fazer a consulta das listas de tarefas de um usuário, utilizando do related_name definido no modelo TaskList.
        # task_lists = request.user.task_lists.prefetch_related("tasks")

        context = {"tasks": tasks}
        return render(request, "task_list.html", context)


class CompleteTaskView(View):
    def post(self, request, task_id):
        task = get_object_or_404(Task, id=task_id, user=request.user)
        task.is_done = True
        task.save()
        return redirect("task_list")


class CreateTaskView(LoginRequiredMixin, View):
    def get(self, request):
        form = TaskForm(user=request.user)

        context = {"form": form}
        return render(request, "create_task.html", context)

    def post(self, request):
        form = TaskForm(request.POST)

        if form.is_valid():
            # The save(commit=False) method is used to create a Task instance from the form data without saving it to the database immediately. This allows you to modify the instance before saving it.
            # It create a task object from the form data but does not save it to the database yet. This allows you to set additional fields (like user) before saving the object.
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            
            notify_create_task.delay(task.id)

            categories = form.cleaned_data["categories"]
            for category in categories:
                TaskCategory.objects.create(task=task, category=category)
            
            return redirect("task_list")
        
        context = {"form": form}
        return render(request, "create_task.html", context)


class RemoveTaskView(View):
    def post(self, request, task_id):
        task = get_object_or_404(Task, id=task_id, user=request.user)
        task.delete()
        return redirect("task_list")
    

class UpdateTaskView(LoginRequiredMixin, View):
    def get(self, request, task_id):
        task = get_object_or_404(Task, id=task_id, user=request.user)
        form = TaskForm(instance=task)

        context = {"form": form}
        return render(request, "update_task.html", context)

    def post(self, request, task_id):
        task = get_object_or_404(Task, id=task_id, user=request.user)
        form = TaskForm(request.POST, instance=task)

        if form.is_valid():
            form.save()
            return redirect("task_list")

        context = {"form": form}
        return render(request, "update_task.html", context)


class RegisterView(View):
    def get(self, request):
        context = {"form": RegisterForm()}
        return render(request, "register.html", context)

    def post(self, request):
        form = RegisterForm(request.POST)

        if form.is_valid():
            User.objects.create_user(
                username=form.cleaned_data["username"],
                password=form.cleaned_data["password"],
            )

            return redirect("login")
        context = {"form": form}
        return render(request, "register.html", context)


class LoginView(View):
    def get(self, request):
        form = LoginForm()
        context = {"form": form}
        return render(request, "login.html", context)

    def post(self, request):
        form = LoginForm(request.POST)

        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]

            user = authenticate(request, username=username, password=password)

            if user:
                login(request, user)
                return redirect("task_list")

            form.add_error(None, "Invalid username or password.")

        context = {"form": form}
        return render(request, "login.html", context)


class LogoutView(View):
    def post(self, request):
        logout(request)
        return redirect("login")
