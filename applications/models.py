import os
from django.db import models
from django.utils import timezone
from clients.models import Client


class Application(models.Model):
    SERVICE_TYPE_CHOICES = [
        ('visa', 'Виза'),
        ('residence_permit', 'Вид на жительство'),
        ('citizenship', 'Гражданство'),
        ('consultation', 'Консультация'),
        ('work_permit', 'Разрешение на работу'),
    ]
    
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('in_review', 'На проверке'),
        ('awaiting_payment', 'Ожидает оплаты'),
        ('in_progress', 'В обработке'),
        ('completed', 'Выполнена'),
        ('cancelled', 'Отменена'),
        ('rejected', 'Отказано'),
    ]
    
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name='applications',
        verbose_name='Клиент'
    )
    
    service_type = models.CharField(
        'Тип услуги',
        max_length=50,
        choices=SERVICE_TYPE_CHOICES,
        default='consultation'
    )
    
    status = models.CharField(
        'Статус',
        max_length=50,
        choices=STATUS_CHOICES,
        default='new'
    )
    
    notes = models.TextField(
        'Комментарий',
        blank=True,
        null=True
    )
    
    destination_country = models.CharField(
        'Страна назначения',
        max_length=100,
        blank=True,
        null=True
    )
    
    desired_date = models.DateField(
        'Желаемая дата',
        blank=True,
        null=True
    )
    
    amount = models.DecimalField(
        'Сумма',
        max_digits=10,
        decimal_places=2,
        default=0
    )
    
    created_at = models.DateTimeField(
        'Дата создания',
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        'Дата обновления',
        auto_now=True
    )
    
    contract_pdf = models.FileField(
        'PDF договор',
        upload_to='contracts/',
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        ordering = ['-created_at']
        permissions = [
            ("can_view_applications", "Может просматривать заявки"),
            ("can_add_application", "Может добавлять заявки"),
            ("can_change_application", "Может изменять заявки"),
            ("can_delete_application", "Может удалять заявки"),
        ]

    def __str__(self):
        return f"Заявка #{self.id} - {self.client} - {self.get_service_type_display()}"


def document_upload_path(instance, filename):
    now = timezone.now()
    return f'documents/{now.year}/{now.month:02d}/client_{instance.application.client.id}/{filename}'


class Document(models.Model):
    DOCUMENT_TYPES = [
        ('passport', 'Паспорт'),
        ('photo', 'Фотография'),
        ('application_form', 'Анкета'),
        ('other', 'Другое'),
    ]
    
    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name='documents',
        verbose_name='Заявка'
    )
    
    document_type = models.CharField(
        'Тип документа',
        max_length=50,
        choices=DOCUMENT_TYPES,
        default='other'
    )
    
    file = models.FileField(
        'Файл',
        upload_to=document_upload_path,
        max_length=500
    )
    
    description = models.TextField(
        'Описание',
        blank=True,
        null=True
    )
    
    uploaded_at = models.DateTimeField('Дата загрузки', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Документ'
        verbose_name_plural = 'Документы'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.get_document_type_display()} - {self.application.client}"
    
    def filename(self):
        return os.path.basename(self.file.name)


class News(models.Model):
    title = models.CharField('Заголовок', max_length=255)
    summary = models.TextField('Краткое содержание')
    full_text = models.TextField('Полный текст')
    image = models.ImageField('Изображение', upload_to='news_images/', blank=True, null=True)
    date = models.DateTimeField('Дата публикации', auto_now_add=True)
    is_important = models.BooleanField('Важная новость', default=False)
    source_url = models.URLField('Ссылка на источник', blank=True, null=True)

    class Meta:
        verbose_name = 'Новость'
        verbose_name_plural = 'Новости'
        ordering = ['-date']

    def __str__(self):
        return self.title