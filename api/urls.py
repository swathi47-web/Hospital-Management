from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('auth/login/', views.login_view, name='login'),
    path('auth/register/', views.register_view, name='register'),
    path('auth/me/', views.get_current_user, name='me'),
    
    # Doctors - Public endpoint for login page
    path('doctors/public/', views.get_all_doctors, name='public_doctors'),
    
    # Doctors - Admin CRUD (This is what your admin page uses)
    path('doctors/', views.manage_doctors, name='doctors_list'),
    path('doctors/<int:id>/', views.manage_doctors, name='doctor_detail'),
    
    
    # Patients
    path('patients/', views.manage_patients, name='patients'),
    path('patients/<int:id>/', views.get_patient_detail, name='patient_detail'),
      # Medical Records - ADD THESE NEW ENDPOINTS
    path('medical-records/', views.manage_medical_records, name='medical_records'),
    path('medical-records/<int:id>/', views.manage_medical_records, name='medical_record_detail'),
    
    # Appointments
    path('appointments/', views.manage_appointments, name='appointments'),
    
    # Dashboard
    path('dashboard/stats/', views.dashboard_stats, name='dashboard_stats'),
    # Billing URLs
    path('bills/', views.manage_bills, name='bills'),
    path('bills/payment/', views.record_payment, name='record_payment'),
    path('bills/<int:id>/', views.get_bill_detail, name='bill_detail'),
    
    # Test
    path('test/', views.test_api, name='test'),
]