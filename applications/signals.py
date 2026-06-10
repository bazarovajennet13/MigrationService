# applications/signals.py

from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Application
from .utils import send_status_notification
from .pdf_generator import generate_contract


@receiver(post_save, sender=Application)
def application_status_changed(sender, instance, created, **kwargs):
    """
    Отправляет уведомление при создании заявки или изменении статуса
    """
    print("=== СИГНАЛ СРАБОТАЛ ===")
    print(f"created={created}, status={instance.status}")
    
    if created:
        print(f"Создана новая заявка #{instance.id} для {instance.client}")
        send_status_notification(instance)
    else:
        try:
            old_instance = Application.objects.get(pk=instance.pk)
            print(f"Старый статус: {old_instance.status}, Новый статус: {instance.status}")
            if old_instance.status != instance.status:
                print(f"Статус изменился! Отправляем письмо...")
                send_status_notification(instance)
            else:
                print("Статус не изменился, письмо не отправляем")
        except Application.DoesNotExist:
            print("Заявка не найдена в БД")
            pass
        if instance.status == 'completed':
            print("Статус 'Выполнена' - генерируем PDF")
            generate_contract(instance) 