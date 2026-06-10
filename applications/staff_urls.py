# applications/staff_urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.staff_dashboard, name='staff_dashboard'),
    path('clients/', views.client_list, name='staff_clients'),
    path('clients/add/', views.client_create, name='staff_client_create'),
    path('clients/<int:pk>/edit/', views.client_edit, name='staff_client_edit'),
    path('clients/<int:pk>/delete/', views.client_delete, name='staff_client_delete'),
    path('applications/', views.application_list, name='staff_applications'),
    path('applications/add/', views.application_create, name='staff_application_create'),
    path('applications/<int:pk>/edit/', views.application_edit, name='staff_application_edit'),
    path('applications/<int:pk>/delete/', views.application_delete, name='staff_application_delete'),
]