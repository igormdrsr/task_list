from django.contrib import admin
from .models import Task
from django_celery_beat.models import PeriodicTask, IntervalSchedule, CrontabSchedule

# Register your models here.
admin.site.register(Task)