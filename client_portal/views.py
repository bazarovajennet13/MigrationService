from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.urls import reverse, reverse_lazy
from django.contrib import messages
from django.conf import settings
from django.core.mail import send_mail
from clients.models import Client
from applications.models import Application
from .news_data import NEWS_ITEMS
from .forms import (
    ClientRegistrationForm, ClientBaseForm, PassportForm, AddressForm,
    PassportCopyForm, ClientApplicationForm, DocumentForm
)


SERVICE_TYPE_MAP = {
    'rvp': 'residence_permit',
    'vnzh': 'residence_permit',
    'patent': 'work_permit',
    'citizenship': 'citizenship',
    'visa': 'visa',
    'work_permit': 'work_permit',
    'consultation': 'consultation',
}

def custom_logout(request):
    logout(request)
    return redirect('client_portal:login')

class CustomLoginView(LoginView):
    template_name = 'client_portal/login.html'
    def get_success_url(self):
        if self.request.user.is_staff:
            return reverse('admin:index')
        return reverse('client_portal:profile_main')

def home(request):
    return render(request, 'client_portal/home.html')

def register(request):
    if request.method == 'POST':
        form = ClientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('client_portal:profile_main')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{form.fields[field].label}: {error}")
    else:
        form = ClientRegistrationForm()
    return render(request, 'client_portal/register.html', {'form': form})

@login_required
def profile_main(request):
    client = get_object_or_404(Client, user=request.user)
    recent_applications = client.applications.all().order_by('-created_at')[:5]
    has_passport_copy = bool(client.passport_copy)
    return render(request, 'client_portal/profile_main.html', {
        'client': client,
        'recent_applications': recent_applications,
        'has_passport_copy': has_passport_copy,
    })

@login_required
def edit_profile(request):
    client = get_object_or_404(Client, user=request.user)
    if request.method == 'POST':
        base_form = ClientBaseForm(request.POST, instance=client)
        passport_form = PassportForm(request.POST, instance=client)
        address_form = AddressForm(request.POST, instance=client)
        if base_form.is_valid() and passport_form.is_valid() and address_form.is_valid():
            base_form.save()
            passport_form.save()
            address_form.save()
            messages.success(request, 'Все данные успешно обновлены.')
            return redirect('client_portal:profile_main')
        else:
            messages.error(request, 'Исправьте ошибки в формах.')
    else:
        base_form = ClientBaseForm(instance=client)
        passport_form = PassportForm(instance=client)
        address_form = AddressForm(instance=client)
    return render(request, 'client_portal/edit_profile.html', {
        'base_form': base_form,
        'passport_form': passport_form,
        'address_form': address_form,
    })

@login_required
def upload_passport_copy(request):
    client = get_object_or_404(Client, user=request.user)
    if request.method == 'POST':
        form = PassportCopyForm(request.POST, request.FILES, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, 'Копия паспорта загружена.')
            return redirect('client_portal:profile_main')
        else:
            messages.error(request, 'Ошибка загрузки файла.')
    else:
        form = PassportCopyForm(instance=client)
    return render(request, 'client_portal/upload_passport_copy.html', {'form': form})

@login_required
def my_applications(request):
    client = get_object_or_404(Client, user=request.user)
    applications = client.applications.all().order_by('-created_at')
    return render(request, 'client_portal/my_applications.html', {'applications': applications})

def service_detail(request, service_code):
    service_data = {
        'rvp': {'name': 'Разрешение на временное проживание (РВП)', 'description': 'РВП позволяет иностранному гражданину временно проживать на территории РФ.', 'requirements': 'Паспорт, миграционная карта, госпошлина, сертификат о знании языка.', 'duration': 'до 6 месяцев', 'cost': 3500},
        'vnzh': {'name': 'Вид на жительство (ВНЖ)', 'description': 'ВНЖ даёт право постоянно проживать в РФ.', 'requirements': 'Паспорт, РВП, справка о доходах, знание языка.', 'duration': 'до 8 месяцев', 'cost': 5000},
        'patent': {'name': 'Патент на работу', 'description': 'Патент позволяет легально работать в РФ у физических лиц.', 'requirements': 'Паспорт, миграционная карта, договор, справка об отсутствии ВИЧ.', 'duration': 'до 10 дней', 'cost': 2000},
        'citizenship': {'name': 'Гражданство РФ', 'description': 'Оформление гражданства Российской Федерации.', 'requirements': 'ВНЖ, отказ от предыдущего гражданства, знание языка.', 'duration': 'до 1 года', 'cost': 10000},
        'visa': {'name': 'Виза в РФ', 'description': 'Оформление визы для въезда в РФ.', 'requirements': 'Загранпаспорт, фото, анкета, страховка.', 'duration': 'до 15 дней', 'cost': 1500},
        'work_permit': {'name': 'Разрешение на работу', 'description': 'Разрешение на работу для иностранных граждан.', 'requirements': 'Паспорт, диплом, договор, медсправка.', 'duration': 'до 30 дней', 'cost': 4000},
        'consultation': {'name': 'Консультация', 'description': 'Профессиональная консультация по миграционным вопросам.', 'requirements': 'Не требуется', 'duration': '1 час', 'cost': 1000},
        'fingerprinting': {'name': 'Обязательная дактилоскопия','description': 'Обязательная процедура сбора отпечатков пальцев и фотографирования для иностранных граждан.','requirements': 'Паспорт, миграционная карта, чек об оплате госпошлины.','duration': 'до 30 минут','cost': 1500,},
        'patent_payment': {'name': 'Оплата патента','description': 'Оплата фиксированного авансового платежа по патенту на работу. Стоимость зависит от региона.','requirements': 'Данные патента, ИНН, банковская карта.','duration': 'мгновенно','cost': 0, },}
    if service_code not in service_data:
        return redirect('client_portal:home')
    return render(request, 'client_portal/service_detail.html', {'service': service_data[service_code], 'service_code': service_code})

@login_required
def create_application(request):
    client = get_object_or_404(Client, user=request.user)
    initial = {}
    service_type = request.GET.get('service_type')
    if service_type and service_type in SERVICE_TYPE_MAP:
        initial['service_type'] = SERVICE_TYPE_MAP[service_type]
    if request.method == 'POST':
        form = ClientApplicationForm(request.POST)
        if form.is_valid():
            app = form.save(commit=False)
            app.client = client
            app.status = 'new'
            amount_map = {'visa':1500, 'residence_permit':5000, 'citizenship':10000, 'consultation':1000, 'work_permit':4000}
            app.amount = amount_map.get(app.service_type, 0)
            app.save()
            messages.success(request, 'Заявка создана.')
            return redirect('client_portal:my_applications')
    else:
        form = ClientApplicationForm(initial=initial)
    return render(request, 'client_portal/create_application.html', {'form': form, 'client': client})

@login_required
def application_detail(request, pk):
    client = get_object_or_404(Client, user=request.user)
    application = get_object_or_404(Application, pk=pk, client=client)
    return render(request, 'client_portal/application_detail.html', {'application': application})

@login_required
def add_document(request, pk):
    client = get_object_or_404(Client, user=request.user)
    application = get_object_or_404(Application, pk=pk, client=client)
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.application = application
            doc.save()
            messages.success(request, 'Документ загружен.')
            return redirect('client_portal:application_detail', pk=application.id)
    else:
        form = DocumentForm()
    return render(request, 'client_portal/add_document.html', {'form': form, 'application': application})



class CustomPasswordChangeView(PasswordChangeView):
    template_name = 'client_portal/password_change.html'
    success_url = reverse_lazy('client_portal:profile_main')

    def form_valid(self, form):
        messages.success(self.request, 'Пароль успешно изменён.')
        return super().form_valid(form)

@login_required
def pay_patent(request):
    client = get_object_or_404(Client, user=request.user)
    if request.method == 'POST':
        return render(request, 'client_portal/sberbank_receipt.html', {'client': client})
    return render(request, 'client_portal/pay_patent_form.html', {'client': client})

def check_status(request):
    status_info = None
    if request.method == 'POST':
        app_id = request.POST.get('application_id')
        try:
            application = Application.objects.get(id=app_id)
            status_info = {
                'id': application.id,
                'status': application.get_status_display(),
                'service': application.get_service_type_display(),
                'created_at': application.created_at,
                'client_name': application.client.get_full_name(),
            }
        except Application.DoesNotExist:
            status_info = {'error': 'Заявка с таким номером не найдена.'}
    return render(request, 'client_portal/check_status.html', {'status': status_info})

@login_required
def get_inn(request):
    return render(request, 'client_portal/get_inn.html')

@login_required
def receipt(request):
    client = get_object_or_404(Client, user=request.user)
    if request.method == 'POST':
        amount = request.POST.get('amount', 0)
        return render(request, 'client_portal/receipt_template.html', {'client': client, 'amount': amount})
    return render(request, 'client_portal/receipt_form.html')

@login_required
def appointment(request):
    if request.method == 'POST':
        date = request.POST.get('date')
        time = request.POST.get('time')
        message = f'Запись от {request.user.username} на {date} в {time}'
        send_mail(
            'Предварительная запись',
            message,
            settings.DEFAULT_FROM_EMAIL,
            ['manager@example.com'],  # замените на реальный email
            fail_silently=False,
        )
        messages.success(request, 'Запись отправлена, с вами свяжутся.')
        return redirect('client_portal:home')
    return render(request, 'client_portal/appointment_form.html')

@login_required
def home_redirect(request):
    if request.user.is_staff:
        return redirect('/staff/')
    else:
        return redirect('/client/')