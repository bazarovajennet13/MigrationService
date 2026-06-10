# applications/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from clients.models import Client          # правильный импорт
from .models import Application
from .forms import ClientForm, ApplicationForm

def redirect_after_login(request):
    if request.user.is_staff:
        return redirect('staff_dashboard')
    else:
        return redirect('client_portal:home')

# === Дашборд ===
@staff_member_required
def staff_dashboard(request):
    total_clients = Client.objects.count()
    total_applications = Application.objects.count()
    recent_applications = Application.objects.order_by('-created_at')[:5]
    context = {
        'total_clients': total_clients,
        'total_applications': total_applications,
        'recent_applications': recent_applications,
    }
    return render(request, 'staff/dashboard.html', context)


# === Клиенты ===
@staff_member_required
def client_list(request):
    clients = Client.objects.all()
    return render(request, 'staff/client_list.html', {'clients': clients})


@staff_member_required
def client_create(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('staff_clients')
    else:
        form = ClientForm()
    return render(request, 'staff/client_form.html', {'form': form, 'title': 'Добавить клиента'})


@staff_member_required
def client_edit(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            return redirect('staff_clients')
    else:
        form = ClientForm(instance=client)
    return render(request, 'staff/client_form.html', {'form': form, 'title': 'Редактировать клиента'})


@staff_member_required
def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk)
    client.delete()
    return redirect('staff_clients')


# === Заявки ===
@staff_member_required
def application_list(request):
    applications = Application.objects.all()
    return render(request, 'staff/application_list.html', {'applications': applications})


@staff_member_required
def application_create(request):
    if request.method == 'POST':
        form = ApplicationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('staff_applications')
    else:
        form = ApplicationForm()
    return render(request, 'staff/application_form.html', {'form': form, 'title': 'Создать заявку'})


@staff_member_required
def application_edit(request, pk):
    app = get_object_or_404(Application, pk=pk)
    if request.method == 'POST':
        form = ApplicationForm(request.POST, instance=app)
        if form.is_valid():
            form.save()
            return redirect('staff_applications')
    else:
        form = ApplicationForm(instance=app)
    return render(request, 'staff/application_form.html', {'form': form, 'title': 'Редактировать заявку'})


@staff_member_required
def application_delete(request, pk):
    app = get_object_or_404(Application, pk=pk)
    app.delete()
    return redirect('staff_applications')