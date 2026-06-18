from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Doctor, Patient, Appointment, MedicalRecord, Billing, Department, LeaveRequest, Notification

class CustomUserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'role', 'is_active']
    list_filter = ['role', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('role', 'phone', 'address', 'profile_picture')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Additional Info', {'fields': ('role', 'phone', 'address')}),
    )

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['user', 'specialty', 'experience', 'status']
    list_filter = ['specialty', 'status']
    search_fields = ['user__first_name', 'user__last_name', 'specialty']

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['user', 'blood_group', 'primary_doctor']
    list_filter = ['blood_group']
    search_fields = ['user__first_name', 'user__last_name']

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'appointment_date', 'appointment_time', 'status']
    list_filter = ['status', 'appointment_date']
    search_fields = ['patient__user__first_name', 'doctor__user__first_name']

admin.site.register(User, CustomUserAdmin)
admin.site.register(MedicalRecord)
admin.site.register(Billing)
admin.site.register(Department)
admin.site.register(LeaveRequest)
admin.site.register(Notification)