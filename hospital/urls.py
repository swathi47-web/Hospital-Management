from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    
    # HTML Pages
    path('', TemplateView.as_view(template_name='index.html'), name='home'),
    path('login.html', TemplateView.as_view(template_name='login.html'), name='login'),
    path('register.html', TemplateView.as_view(template_name='register.html'), name='register'),
    path('admin.html', TemplateView.as_view(template_name='admin.html'), name='admin'),
    path('dashboard.html', TemplateView.as_view(template_name='dashboard.html'), name='dashboard'),
    path('home.html', TemplateView.as_view(template_name='home.html'), name='home'),
    path('appointments.html', TemplateView.as_view(template_name='appointments.html'), name='appointments'),
    path('medical-records.html', TemplateView.as_view(template_name='medical-records.html'), name='medical_records'),
    path('patient-register.html', TemplateView.as_view(template_name='patient-register.html'), name='patient_register'),
    path('billing.html', TemplateView.as_view(template_name='billing.html'), name='billing'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)