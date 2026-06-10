from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    path('', RedirectView.as_view(url='/client/', permanent=False)),
    path('admin/', admin.site.urls),
    path('staff/', include('applications.staff_urls')),
    path('client/', include('client_portal.urls')),
    #path('', views.redirect_after_login, name='home_redirect'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)