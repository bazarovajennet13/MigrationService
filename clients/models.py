from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator

class Client(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='client_profile')
    first_name = models.CharField('Имя', max_length=100)
    last_name = models.CharField('Фамилия', max_length=100)
    middle_name = models.CharField('Отчество', max_length=100, blank=True, null=True)

    passport_series = models.CharField('Серия паспорта', max_length=10, blank=True, null=True)
    passport_number = models.CharField('Номер паспорта', max_length=20, blank=True, null=True)
    passport_issued_by = models.CharField('Кем выдан', max_length=255, blank=True, null=True)
    passport_issued_date = models.DateField('Дата выдачи', blank=True, null=True)

    phone_regex = RegexValidator(regex=r'^\+7\d{10}$', message="Номер телефона должен быть в формате +7XXXXXXXXXX")
    phone = models.CharField(max_length=20, blank=False, null=False, verbose_name='Телефон')#phone = models.CharField(max_length=12, validators=[phone_regex], verbose_name='Телефон')  # без unique=True
    email = models.EmailField('Email', blank=True, null=True)

    date_of_birth = models.DateField('Дата рождения', blank=True, null=True)
    country_of_citizenship = models.CharField('Гражданство', max_length=100, default='Россия')
    address = models.TextField('Адрес проживания', blank=True)
    notes = models.TextField('Заметки', blank=True)

    # Новое поле для копии паспорта
    passport_copy = models.FileField('Копия паспорта', upload_to='passport_copies/', blank=True, null=True)

    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    is_active = models.BooleanField('Активен', default=True)

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'
        ordering = ['-created_at']
        permissions = [
            ("can_view_clients", "Может просматривать клиентов"),
            ("can_add_client", "Может добавлять клиентов"),
            ("can_change_client", "Может изменять клиентов"),
            ("can_delete_client", "Может удалять клиентов"),
        ]

    def __str__(self):
        return f"{self.last_name} {self.first_name}"

    def get_full_name(self):
        if self.middle_name:
            return f"{self.last_name} {self.first_name} {self.middle_name}"
        return f"{self.last_name} {self.first_name}"