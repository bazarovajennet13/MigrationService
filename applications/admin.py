from django.contrib import admin
from django.http import HttpResponseRedirect
from django.urls import path
from .models import Application, Document
from .pdf_generator import generate_contract


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'service_type', 'status', 'amount', 'created_at')
    search_fields = ('client__last_name', 'client__first_name', 'notes')
    list_filter = ('status', 'service_type')
    readonly_fields = ('created_at', 'updated_at')

    actions = ['generate_pdf_for_applications']
    
    def generate_pdf_for_applications(self, request, queryset):
        for application in queryset:
            result = generate_contract(application)
            if result:
                self.message_user(request, f"PDF для заявки #{application.id} создан: {result}")
            else:
                self.message_user(request, f"Ошибка создания PDF для заявки #{application.id}", level='ERROR')
    generate_pdf_for_applications.short_description = "Сгенерировать PDF договор для выбранных заявок"

    class Media:
        css = {
            'all': ('admin/css/custom.css',)
        }