from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from .models import Task, TaskCategory, TaskList
from .forms import LoginForm, TaskForm, RegisterForm, ContactForm
from .tasks import notify_create_task


# Create your views here.
class HomeView(View):
    def get(self, request):
        return render(request, "home.html")


class TaskListView(LoginRequiredMixin, View):
    def get(self, request):
        list_name = request.GET.get("list_name", "")
        task_title = request.GET.get("task_title", "")
        # print(dir(request))

        tasks = (
            Task.objects.filter(task_list__user=request.user)
            .select_related("task_list")
            .prefetch_related("task_categories__category")
        )

        if list_name:
            tasks = tasks.filter(task_list__name__icontains=list_name)

        if task_title:
            tasks = tasks.filter(title__icontains=task_title)

        context = {"tasks": tasks, "list_name": list_name, "task_title": task_title}
        return render(request, "task_list.html", context)


class CompleteTaskView(View):
    def post(self, request, *arg, **kwargs):
        task_id = kwargs.get("task_id")
        print("task id:", task_id)
        task = get_object_or_404(Task, id=task_id, task_list__user=request.user)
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
            task = form.save()

            notify_create_task.delay(task.id)

            categories = form.cleaned_data["categories"]
            for category in categories:
                TaskCategory.objects.create(task=task, category=category)

            selected_list = form.cleaned_data["lists"]
            if selected_list:
                task.task_list = selected_list
                task.save()

            return redirect("task_list")

        context = {"form": form}
        return render(request, "create_task.html", context)


class RemoveTaskView(View):
    def post(self, request, task_id):
        task = get_object_or_404(Task.objects.select_related("task_list"), id=task_id, task_list__user=request.user)
        task.delete()
        return redirect("task_list")


class UpdateTaskView(LoginRequiredMixin, View):
    def get(self, request, task_id):
        task = get_object_or_404(Task, id=task_id, task_list__user=request.user)
        form = TaskForm(instance=task)

        context = {"form": form}
        return render(request, "update_task.html", context)

    def post(self, request, task_id):
        task = get_object_or_404(Task, id=task_id, task_list__user=request.user)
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


class TestingForm(View):
    def get(self, request):
        initial_data = {
            "subject": "Hi there!",
            "message": "Hello, world!",
            "sender": "foo123@example.com",
            "cc_myself": True,
            "user": request.user
        }
        form = ContactForm(initial=initial_data)
        print(form.is_bound)
        context = {"form": form}
        return render(request, "testing_form.html", context)

    def post(self, request):
        form = ContactForm(request.POST)
        if form.is_valid():
            print(form.cleaned_data)
            # your_name = form.cleaned_data.get("your_name")
            # email = form.cleaned_data.get("email")
            # print("cleaned_data: ", your_name, email)
            # print(form.cleaned_data)

        # print(dir(form))
        # print(form.cleaned_data)
        context = {"form": form}
        return render(request, "testing_form.html", context)
