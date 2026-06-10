from django.contrib import admin
from .models import Client

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('id', 'last_name', 'first_name', 'phone', 'email', 'created_at')
    list_display_links = ('id', 'last_name')
    search_fields = ('last_name', 'first_name', 'phone', 'email', 'passport_number')
    list_filter = ('is_active', 'country_of_citizenship', 'created_at')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Пользователь', {
            'fields': ('user', 'is_active')
        }),
        ('Личные данные', {
            'fields': ('last_name', 'first_name', 'middle_name', 'date_of_birth')
        }),
        ('Паспортные данные', {
            'fields': ('passport_series', 'passport_number', 'passport_issued_by', 'passport_issued_date')
        }),
        ('Контактные данные', {
            'fields': ('phone', 'email', 'country_of_citizenship', 'address')
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    class Media:
        css = {
            'all': ('admin/css/custom.css',)
        }