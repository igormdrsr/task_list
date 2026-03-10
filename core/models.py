from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    name = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="categories")

    def __str__(self):
        return self.name


class TaskList(models.Model):
    name = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="task_lists")

    def __str__(self):
        return self.name


class Task(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    is_done = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    # Representa a qual lista(TaskList) a tarefa pertence.
    # Uma tarefa pertence a apenas uma lista, mas uma lista pode ter várias tarefas.
    task_list = models.ForeignKey(
        TaskList, on_delete=models.CASCADE, related_name="tasks", null=True, blank=True
    )

    def __str__(self):
        return self.title


class TaskCategory(models.Model):
    task = models.ForeignKey(
        Task, on_delete=models.CASCADE, related_name="task_categories"
    )
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="category_tasks"
    )

    class Meta:
        unique_together = ("task", "category")
