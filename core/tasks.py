from celery import shared_task

@shared_task
def notify_create_task(task_id):
    print(f"Tarefa criada com ID: {task_id}")

@shared_task
def periodic_task():
    print("Task periódica funcionando!")