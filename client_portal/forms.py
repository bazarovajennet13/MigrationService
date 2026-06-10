from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from clients.models import Client
from applications.models import Application, Document

# === Регистрационная форма ===
class ClientRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=100, required=True, label='Имя')
    last_name = forms.CharField(max_length=100, required=True, label='Фамилия')
    phone = forms.CharField(max_length=20, required=True, label='Телефон')  # исправлено
    email = forms.EmailField(required=False, label='Email')

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'phone', 'email', 'password1', 'password2')

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        # Временно отключаем проверки для теста:
        # if not phone.startswith('+7'):
        #     raise forms.ValidationError('Номер должен начинаться с +7')
        # if Client.objects.filter(phone=phone).exists():
        #     raise forms.ValidationError('Пользователь с таким номером телефона уже зарегистрирован')
        return phone

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Пароли не совпадают.")
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        # Временно генерируем username без привязки к телефону (телефон может быть любым)
        user.username = self.cleaned_data['phone']  # или просто generate unique
        user.email = self.cleaned_data.get('email', '')
        if commit:
            user.save()
            Client.objects.create(
                user=user,
                first_name=self.cleaned_data['first_name'],
                last_name=self.cleaned_data['last_name'],
                phone=self.cleaned_data['phone'],
                email=user.email,
            )
        return user

# === Форма для вкладки "Основное" ===
class ClientBaseForm(forms.ModelForm):
    first_name = forms.CharField(max_length=100, required=True, label='Имя')
    last_name = forms.CharField(max_length=100, required=True, label='Фамилия')
    phone = forms.CharField(max_length=20, required=True, label='Телефон')  # было max_length=12, но увеличим
    email = forms.EmailField(required=False, label='Email')
    date_of_birth = forms.DateField(required=False, label='Дата рождения', widget=forms.DateInput(attrs={'type': 'date'}))

    class Meta:
        model = Client
        fields = ('first_name', 'last_name', 'phone', 'email', 'date_of_birth')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['email'].initial = self.instance.user.email
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:
            # Если хотите проверку +7, раскомментируйте:
            # if not phone.startswith('+7'):
            #     raise forms.ValidationError('Номер должен начинаться с +7')
            # Проверка уникальности – временно отключим
            pass
        return phone

    def save(self, commit=True):
        client = super().save(commit=False)
        if commit:
            client.save()
            user = client.user
            user.first_name = self.cleaned_data['first_name']
            user.last_name = self.cleaned_data['last_name']
            user.email = self.cleaned_data['email']
            user.save()
        return client


# === Форма для вкладки "Паспортные данные" ===
class PassportForm(forms.ModelForm):
    COUNTRY_CHOICES = [
        ('ru', 'Россия'),
        ('by', 'Беларусь'),
        ('kz', 'Казахстан'),
        ('ua', 'Украина'),
        ('uz', 'Узбекистан'),
        ('tj', 'Таджикистан'),
        ('kg', 'Кыргызстан'),
        ('other', 'Другая страна'),
    ]

    country = forms.ChoiceField(choices=COUNTRY_CHOICES, label='Страна паспорта', required=True, initial='ru')

    class Meta:
        model = Client
        fields = ('passport_series', 'passport_number', 'passport_issued_by', 'passport_issued_date')
        widgets = {
            'passport_issued_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Установка начального значения country
        if self.instance and self.instance.country_of_citizenship:
            for code, name in self.COUNTRY_CHOICES:
                if self.instance.country_of_citizenship.lower() in name.lower():
                    self.fields['country'].initial = code
                    break
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')

    def save(self, commit=True):
        client = super().save(commit=False)
        country_code = self.cleaned_data['country']
        country_name = dict(self.COUNTRY_CHOICES).get(country_code, '')
        if country_name:
            client.country_of_citizenship = country_name
        if commit:
            client.save()
        return client

# === Форма для вкладки "Адрес и гражданство" ===
class AddressForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ('country_of_citizenship', 'address')
        widgets = {
            'address': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')


# === Форма для загрузки копии паспорта (новая) ===
class PassportCopyForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ('passport_copy',)
        widgets = {
            'passport_copy': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['passport_copy'].required = False


# === Формы для заявок и документов ===
class ClientApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['service_type', 'destination_country', 'desired_date', 'notes']
        widgets = {
            'desired_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'service_type': forms.Select(attrs={'class': 'form-select'}),
            'destination_country': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')


class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ['document_type', 'file', 'description']
        widgets = {
            'document_type': forms.Select(attrs={'class': 'form-select'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')