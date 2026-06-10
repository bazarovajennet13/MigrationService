# applications/utils.py

from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings


def send_status_notification(application):
    """
    Отправляет уведомление клиенту о смене статуса заявки
    """
    print("=== ФУНКЦИЯ send_status_notification ВЫЗВАНА ===")
    
    # Получаем email клиента
    client_email = application.client.email
    client_name = application.client.get_full_name()
    
    print(f"Клиент: {client_name}, Email: {client_email}")
    
    # Если у клиента нет email, выходим
    if not client_email:
        print(f"У клиента {client_name} нет email для уведомления")
        return
    
    # Получаем человекочитаемые названия
    service_type_display = application.get_service_type_display()
    status_display = application.get_status_display()
    
    print(f"Тип услуги: {service_type_display}")
    print(f"Статус: {status_display}")
    
    # Тема письма
    subject = f"Изменение статуса заявки #{application.id} - {status_display}"
    
    # HTML-контекст для шаблона
    context = {
        'client_name': client_name,
        'application_id': application.id,
        'service_type': service_type_display,
        'status': status_display,
        'destination_country': application.destination_country or 'не указана',
        'notes': application.notes or 'нет',
        'admin_url': 'http://127.0.0.1:8000/admin/applications/application/' + str(application.id) + '/change/'
    }
    
    print(f"Контекст: {context}")
    
    try:
        # Рендерим HTML-шаблон
        html_message = render_to_string('emails/status_change.html', context)
        print("HTML шаблон загружен успешно")
        
        # Создаем текстовую версию
        plain_message = strip_tags(html_message)
        
        # Отправляем письмо
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[client_email],
            html_message=html_message,
            fail_silently=False,
        )
        
        print(f"✅ Письмо отправлено клиенту {client_email}")
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ Ошибка при отправке письма: {e}")