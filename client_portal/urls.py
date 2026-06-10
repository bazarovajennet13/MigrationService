from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .views import CustomLoginView, CustomPasswordChangeView
from .views import custom_logout
from client_portal.views import home_redirect


app_name = 'client_portal'

urlpatterns = [
    path('', views.home, name='home'),
    path('profile/', views.profile_main, name='profile_main'),
    path('register/', views.register, name='register'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', custom_logout, name='logout'),
    path('edit/', views.edit_profile, name='edit_profile'),
    path('upload-passport-copy/', views.upload_passport_copy, name='upload_passport_copy'),
    path('password-change/', CustomPasswordChangeView.as_view(), name='password_change'),
    path('services/<str:service_code>/', views.service_detail, name='service_detail'),
    path('applications/', views.my_applications, name='my_applications'),
    path('applications/create/', views.create_application, name='create_application'),
    path('applications/<int:pk>/', views.application_detail, name='application_detail'),
    path('applications/<int:pk>/add-document/', views.add_document, name='add_document'),
    path('pay-patent/', views.pay_patent, name='pay_patent'),
    path('check-status/', views.check_status, name='check_status'),
    path('get-inn/', views.get_inn, name='get_inn'),
    path('receipt/', views.receipt, name='receipt'),
    path('appointment/', views.appointment, name='appointment'),
    path('services/fingerprinting/', views.service_detail, {'service_code': 'fingerprinting'}, name='service_fingerprinting'),
    path('services/patent-payment/', views.service_detail, {'service_code': 'patent_payment'}, name='service_patent_payment'),
]