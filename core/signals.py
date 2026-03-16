from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Task


@receiver(post_save, sender=Task)
def task_created(sender, instance, created, **kwargs):
    if created:
        print(f"Nova tarefa criada: {instance.title}")