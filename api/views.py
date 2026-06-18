from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from django.contrib.auth.hashers import make_password
from rest_framework_simplejwt.tokens import RefreshToken
from datetime import date
from django.utils import timezone
import json
from django.views.decorators.csrf import csrf_exempt
from decimal import Decimal
from .models import User, Doctor, Patient, Appointment, MedicalRecord, Billing


# ==================== TEST ENDPOINT ====================

@api_view(['GET'])
@permission_classes([AllowAny])
def test_api(request):
    return Response({'message': 'API is working!', 'status': 'success'})


# ==================== AUTHENTICATION ====================

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """Login endpoint for all users"""
    try:
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response({'error': 'Username and password required'}, status=status.HTTP_400_BAD_REQUEST)
        
        user = authenticate(username=username, password=password)
        
        if user:
            refresh = RefreshToken.for_user(user)
            
            user_data = {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user.role,
                'phone': user.phone or '',
            }
            
            # Add doctor specific data
            if user.role == 'doctor' and hasattr(user, 'doctor_profile'):
                user_data['doctor_id'] = user.doctor_profile.id
                user_data['specialty'] = user.doctor_profile.specialty
                user_data['doctor_name'] = f"Dr. {user.get_full_name()}"
            
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': user_data
            })
        
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def register_view(request):
    """Register new user"""
    try:
        data = request.data
        
        # Check if username already exists
        if User.objects.filter(username=data['username']).exists():
            return Response({'error': 'Username already exists'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if email already exists
        if User.objects.filter(email=data['email']).exists():
            return Response({'error': 'Email already registered'}, status=status.HTTP_400_BAD_REQUEST)
        
        user = User.objects.create(
            username=data['username'],
            email=data['email'],
            first_name=data.get('first_name', ''),
            last_name=data.get('last_name', ''),
            role=data.get('role', 'patient'),
            phone=data.get('phone', ''),
            password=make_password(data['password'])
        )
        
        if user.role == 'patient':
            Patient.objects.create(user=user)
        
        return Response({
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user.role
            },
            'message': 'User registered successfully'
        }, status=status.HTTP_201_CREATED)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_current_user(request):
    user = request.user
    user_data = {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'role': user.role,
        'phone': user.phone,
    }
    
    if user.role == 'doctor' and hasattr(user, 'doctor_profile'):
        user_data['doctor'] = {
            'id': user.doctor_profile.id,
            'specialty': user.doctor_profile.specialty,
            'experience': user.doctor_profile.experience,
            'consultation_fee': str(user.doctor_profile.consultation_fee)
        }
    
    return Response(user_data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    try:
        refresh_token = request.data.get('refresh')
        if refresh_token:
            token = RefreshToken(refresh_token)
            token.blacklist()
        return Response({'message': 'Logged out successfully'})
    except:
        return Response({'message': 'Logged out'})


# ==================== DOCTOR ENDPOINTS ====================

@api_view(['GET'])
@permission_classes([AllowAny])  # Public endpoint for login page
def get_all_doctors(request):
    """Get all doctors - PUBLIC endpoint for login page"""
    print("=" * 50)
    print("get_all_doctors API called")
    
    # Get ALL doctors from database
    doctors = Doctor.objects.all().select_related('user')
    
    print(f"Found {doctors.count()} doctors in database")
    
    data = []
    for doctor in doctors:
        doctor_data = {
            'id': doctor.id,
            'name': f"Dr. {doctor.user.get_full_name()}",
            'specialty': doctor.specialty,
            'email': doctor.user.email,
            'phone': doctor.user.phone or '',
            'experience': doctor.experience,
            'room_number': doctor.room_number,
            'status': doctor.status,
            'consultation_fee': str(doctor.consultation_fee),
            'rating': str(doctor.rating)
        }
        data.append(doctor_data)
        print(f"Added doctor: {doctor_data['name']} - ID: {doctor.id}")
    
    print(f"Returning {len(data)} doctors")
    print("=" * 50)
    
    return Response(data)


@api_view(['GET', 'POST', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def manage_doctors(request, id=None):
    """Manage doctors - ADMIN only"""
    user = request.user
    
    if user.role not in ['admin', 'staff']:
        return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)
    
    # GET all doctors
    if request.method == 'GET' and id is None:
        doctors = Doctor.objects.all().select_related('user')
        data = []
        for doctor in doctors:
            data.append({
                'id': doctor.id,
                'name': f"Dr. {doctor.user.get_full_name()}",
                'specialty': doctor.specialty,
                'email': doctor.user.email,
                'phone': doctor.user.phone or '',
                'experience': doctor.experience,
                'room_number': doctor.room_number,
                'status': doctor.status,
                'consultation_fee': str(doctor.consultation_fee)
            })
        return Response(data)
    
    # GET single doctor
    if request.method == 'GET' and id:
        try:
            doctor = Doctor.objects.get(id=id)
            return Response({
                'id': doctor.id,
                'name': f"Dr. {doctor.user.get_full_name()}",
                'specialty': doctor.specialty,
                'email': doctor.user.email,
                'phone': doctor.user.phone or '',
                'experience': doctor.experience,
                'qualification': doctor.qualification,
                'room_number': doctor.room_number,
                'status': doctor.status,
                'consultation_fee': str(doctor.consultation_fee),
                'rating': str(doctor.rating)
            })
        except Doctor.DoesNotExist:
            return Response({'error': 'Doctor not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # POST - Create new doctor
    if request.method == 'POST':
        try:
            data = request.data
            print(f"Creating new doctor: {data}")
            
            # Create username from email
            username = data.get('email', '').split('@')[0]
            base_username = username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1
            
            # Create user for doctor
            name = data.get('name', '').replace('Dr. ', '')
            name_parts = name.split()
            first_name = name_parts[0] if name_parts else ''
            last_name = ' '.join(name_parts[1:]) if len(name_parts) > 1 else ''
            
            user_data = {
                'username': username,
                'email': data.get('email'),
                'first_name': first_name,
                'last_name': last_name,
                'role': 'doctor',
                'phone': data.get('phone', ''),
                'password': make_password('doctor123')
            }
            
            new_user = User.objects.create(**user_data)
            print(f"Created user: {new_user.username} (ID: {new_user.id})")
            
            # Create doctor profile
            doctor = Doctor.objects.create(
                user=new_user,
                specialty=data.get('specialty', ''),
                experience=data.get('experience', 0),
                qualification=data.get('qualification', ''),
                room_number=data.get('room_number', ''),
                consultation_fee=data.get('consultation_fee', 500),
                status='available'
            )
            print(f"Created doctor profile: ID {doctor.id}")
            
            # Verify doctor was saved
            doctor_count = Doctor.objects.count()
            print(f"Total doctors in DB after addition: {doctor_count}")
            
            return Response({
                'id': doctor.id,
                'name': f"Dr. {new_user.get_full_name()}",
                'specialty': doctor.specialty,
                'email': new_user.email,
                'phone': new_user.phone,
                'message': 'Doctor created successfully'
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            print(f"Error creating doctor: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    # PUT - Update doctor
    if request.method == 'PUT' and id:
        try:
            doctor = Doctor.objects.get(id=id)
            data = request.data
            
            if 'specialty' in data:
                doctor.specialty = data['specialty']
            if 'experience' in data:
                doctor.experience = data['experience']
            if 'room_number' in data:
                doctor.room_number = data['room_number']
            if 'consultation_fee' in data:
                doctor.consultation_fee = data['consultation_fee']
            if 'status' in data:
                doctor.status = data['status']
            if 'qualification' in data:
                doctor.qualification = data['qualification']
            
            if 'phone' in data:
                doctor.user.phone = data['phone']
                doctor.user.save()
            
            if 'email' in data:
                doctor.user.email = data['email']
                doctor.user.save()
            
            doctor.save()
            
            return Response({
                'id': doctor.id,
                'name': f"Dr. {doctor.user.get_full_name()}",
                'specialty': doctor.specialty,
                'message': 'Doctor updated successfully'
            })
        except Doctor.DoesNotExist:
            return Response({'error': 'Doctor not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # DELETE - Delete doctor (FIXED VERSION with correct indentation)
    if request.method == 'DELETE' and id:
        try:
            print(f"🗑️ DELETE request received for doctor ID: {id}")
            
            # Get the doctor
            doctor = Doctor.objects.get(id=id)
            doctor_name = f"Dr. {doctor.user.get_full_name()}" if doctor.user else f"Doctor {id}"
            
            # Store user before deleting doctor
            doctor_user = doctor.user
            
            # Delete all related data
            # 1. Delete appointments
            appointments = Appointment.objects.filter(doctor=doctor)
            appointment_count = appointments.count()
            appointments.delete()
            print(f"   Deleted {appointment_count} appointments")
            
            # 2. Delete medical records
            medical_records = MedicalRecord.objects.filter(doctor=doctor)
            record_count = medical_records.count()
            medical_records.delete()
            print(f"   Deleted {record_count} medical records")
            
            # 3. Update patients (set primary_doctor to null)
            patients_updated = Patient.objects.filter(primary_doctor=doctor).update(primary_doctor=None)
            print(f"   Updated {patients_updated} patients")
            
            # 4. Delete the doctor profile
            doctor.delete()
            print(f"   Deleted doctor profile")
            
            # 5. Delete the user
            doctor_user.delete()
            print(f"   Deleted user account")
            
            print(f"✅ Successfully deleted doctor: {doctor_name}")
            
            return Response({
                'success': True,
                'message': f'Doctor {doctor_name} deleted successfully',
                'deleted': {
                    'appointments': appointment_count,
                    'medical_records': record_count,
                    'patients_updated': patients_updated
                }
            }, status=status.HTTP_200_OK)
            
        except Doctor.DoesNotExist:
            print(f"❌ Doctor with ID {id} not found")
            return Response({'error': f'Doctor with ID {id} not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            print(f"❌ Error deleting doctor: {str(e)}")
            import traceback
            traceback.print_exc()
            return Response({'error': f'Failed to delete doctor: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)
    
    return Response({'error': 'Method not allowed'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)


# ==================== PATIENT ENDPOINTS ====================

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def manage_patients(request):
    user = request.user
    
    if request.method == 'GET':
        # For staff and admin - show ALL patients
        # For doctor - show only their patients
        # For patient - show only their own record
        print(f"🔍 User role: {user.role}, Username: {user.username}")
        
        if user.role == 'admin' or user.role == 'staff':
            # Admin and staff can see all patients
            patients = Patient.objects.all().select_related('user')
            print(f"📋 Admin/Staff fetching all patients. Found: {patients.count()}")
        elif user.role == 'doctor' and hasattr(user, 'doctor_profile'):
            # Doctors can see their own patients
            patients = Patient.objects.filter(primary_doctor=user.doctor_profile).select_related('user')
            print(f"📋 Doctor {user.username} fetching their patients. Found: {patients.count()}")
        elif user.role == 'patient' and hasattr(user, 'patient_profile'):
            # Patients can see only their own record
            patients = Patient.objects.filter(user=user).select_related('user')
            print(f"📋 Patient {user.username} fetching their record. Found: {patients.count()}")
        else:
            # Fallback - show all patients
            patients = Patient.objects.all().select_related('user')
            print(f"📋 Fallback - fetching all patients. Found: {patients.count()}")
        
        data = []
        for patient in patients:
            data.append({
                'id': patient.id,
                'name': patient.user.get_full_name(),
                'email': patient.user.email,
                'phone': patient.user.phone or '',
                'blood_group': patient.blood_group,
                'date_of_birth': patient.date_of_birth,
                'medical_history': patient.medical_history,
                'created_at': patient.created_at
            })
        print(f"📤 Returning {len(data)} patients to client")
        return Response(data)
    
    if request.method == 'POST':
        try:
            data = request.data
            print(f"📝 Creating new patient with data: {data}")
            
            # Generate username from email or name
            if data.get('email'):
                username = data.get('email').split('@')[0]
            else:
                username = data.get('name', '').lower().replace(' ', '')
            
            base_username = username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1
            
            name_parts = data.get('name', '').split()
            first_name = name_parts[0] if name_parts else ''
            last_name = ' '.join(name_parts[1:]) if len(name_parts) > 1 else ''
            
            user_data = {
                'username': username,
                'email': data.get('email', ''),
                'first_name': first_name,
                'last_name': last_name,
                'role': 'patient',
                'phone': data.get('phone', ''),
                'password': make_password('patient123')
            }
            
            new_user = User.objects.create(**user_data)
            print(f"✅ Created user: {new_user.username} (ID: {new_user.id})")
            
            patient = Patient.objects.create(
                user=new_user,
                date_of_birth=data.get('date_of_birth'),
                blood_group=data.get('blood_group'),
                emergency_contact_name=data.get('emergency_contact_name'),
                emergency_contact_phone=data.get('emergency_contact_phone'),
                medical_history=data.get('medical_history'),
                primary_doctor_id=data.get('primary_doctor_id')
            )
            print(f"✅ Created patient profile: ID {patient.id}")
            
            return Response({
                'id': patient.id,
                'name': new_user.get_full_name(),
                'message': 'Patient registered successfully'
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            print(f"❌ Error creating patient: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_patient_detail(request, id):
    try:
        patient = Patient.objects.get(id=id)
        return Response({
            'id': patient.id,
            'name': patient.user.get_full_name(),
            'email': patient.user.email,
            'phone': patient.user.phone,
            'blood_group': patient.blood_group,
            'date_of_birth': patient.date_of_birth,
            'medical_history': patient.medical_history,
            'emergency_contact_name': patient.emergency_contact_name,
            'emergency_contact_phone': patient.emergency_contact_phone
        })
    except Patient.DoesNotExist:
        return Response({'error': 'Patient not found'}, status=status.HTTP_404_NOT_FOUND)


# ==================== APPOINTMENT ENDPOINTS ====================

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def manage_appointments(request):
    user = request.user
    
    if request.method == 'GET':
        if user.role == 'admin':
            appointments = Appointment.objects.all().select_related('patient', 'doctor')
        elif user.role == 'doctor' and hasattr(user, 'doctor_profile'):
            appointments = Appointment.objects.filter(doctor=user.doctor_profile)
        elif user.role == 'patient' and hasattr(user, 'patient_profile'):
            appointments = Appointment.objects.filter(patient=user.patient_profile)
        else:
            appointments = Appointment.objects.all()
        
        data = []
        for apt in appointments:
            data.append({
                'id': apt.id,
                'patient': apt.patient.user.get_full_name(),
                'patient_id': apt.patient.id,
                'doctor': f"Dr. {apt.doctor.user.get_full_name()}",
                'doctor_id': apt.doctor.id,
                'date': apt.appointment_date,
                'time': apt.appointment_time.strftime('%I:%M %p') if apt.appointment_time else 'N/A',
                'reason': apt.reason,
                'status': apt.status,
                'created_at': apt.created_at
            })
        return Response(data)
    
    if request.method == 'POST':
        try:
            data = request.data
            
            patient_name = data.get('patient_name')
            patient_phone = data.get('patient_phone')
            patient_email = data.get('patient_email')
            
            patient = None
            if patient_email:
                try:
                    user_obj = User.objects.get(email=patient_email)
                    if hasattr(user_obj, 'patient_profile'):
                        patient = user_obj.patient_profile
                except User.DoesNotExist:
                    pass
            
            if not patient and patient_phone:
                try:
                    user_obj = User.objects.get(phone=patient_phone)
                    if hasattr(user_obj, 'patient_profile'):
                        patient = user_obj.patient_profile
                except User.DoesNotExist:
                    pass
            
            if not patient:
                username = patient_email.split('@')[0] if patient_email else patient_phone
                base_username = username
                counter = 1
                while User.objects.filter(username=username).exists():
                    username = f"{base_username}{counter}"
                    counter += 1
                
                name_parts = patient_name.split()
                first_name = name_parts[0] if name_parts else ''
                last_name = ' '.join(name_parts[1:]) if len(name_parts) > 1 else ''
                
                new_user = User.objects.create(
                    username=username,
                    email=patient_email or '',
                    first_name=first_name,
                    last_name=last_name,
                    role='patient',
                    phone=patient_phone,
                    password=make_password('patient123')
                )
                patient = Patient.objects.create(user=new_user)
            
            doctor_id = data.get('doctor_id')
            try:
                doctor = Doctor.objects.get(id=doctor_id)
            except Doctor.DoesNotExist:
                return Response({'error': 'Doctor not found'}, status=status.HTTP_404_NOT_FOUND)
            
            appointment = Appointment.objects.create(
                patient=patient,
                doctor=doctor,
                appointment_date=data.get('appointment_date'),
                appointment_time=data.get('appointment_time'),
                reason=data.get('reason', ''),
                status='scheduled'
            )
            
            return Response({
                'id': appointment.id,
                'message': 'Appointment booked successfully'
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_appointment(request, id):
    try:
        appointment = Appointment.objects.get(id=id)
        data = request.data
        
        if 'status' in data:
            appointment.status = data['status']
        if 'appointment_date' in data:
            appointment.appointment_date = data['appointment_date']
        if 'appointment_time' in data:
            appointment.appointment_time = data['appointment_time']
        
        appointment.save()
        return Response({'message': 'Appointment updated successfully'})
    except Appointment.DoesNotExist:
        return Response({'error': 'Appointment not found'}, status=status.HTTP_404_NOT_FOUND)


# ==================== DASHBOARD STATS ====================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    user = request.user
    
    if user.role in ['admin', 'staff']:
        stats = {
            'total_patients': Patient.objects.count(),
            'total_doctors': Doctor.objects.count(),
            'total_appointments_today': Appointment.objects.filter(appointment_date=date.today()).count(),
            'pending_approvals': 0
        }
    elif user.role == 'doctor' and hasattr(user, 'doctor_profile'):
        stats = {
            'total_patients': Patient.objects.filter(primary_doctor=user.doctor_profile).count(),
            'total_doctors': 1,
            'total_appointments_today': Appointment.objects.filter(doctor=user.doctor_profile, appointment_date=date.today()).count(),
            'pending_approvals': Appointment.objects.filter(doctor=user.doctor_profile, status='scheduled').count()
        }
    else:
        stats = {
            'total_patients': 0,
            'total_doctors': Doctor.objects.count(),
            'total_appointments_today': Appointment.objects.filter(patient__user=user, appointment_date=date.today()).count(),
            'pending_approvals': 0
        }
    
    return Response(stats)


# ==================== MEDICAL RECORDS ENDPOINTS ====================

@api_view(['GET', 'POST', 'DELETE'])
@permission_classes([IsAuthenticated])
def manage_medical_records(request, id=None):
    """Manage medical records - Staff/Admin/Doctor can access"""
    user = request.user
    
    # GET all medical records
    if request.method == 'GET' and id is None:
        # Different access based on role
        if user.role == 'admin':
            records = MedicalRecord.objects.all().select_related('patient', 'patient__user', 'doctor', 'doctor__user')
        elif user.role == 'doctor' and hasattr(user, 'doctor_profile'):
            records = MedicalRecord.objects.filter(doctor=user.doctor_profile).select_related('patient', 'patient__user', 'doctor', 'doctor__user')
        elif user.role == 'staff':
            records = MedicalRecord.objects.all().select_related('patient', 'patient__user', 'doctor', 'doctor__user')
        elif user.role == 'patient' and hasattr(user, 'patient_profile'):
            records = MedicalRecord.objects.filter(patient=user.patient_profile).select_related('patient', 'patient__user', 'doctor', 'doctor__user')
        else:
            records = MedicalRecord.objects.all().select_related('patient', 'patient__user', 'doctor', 'doctor__user')
        
        data = []
        for record in records:
            # Safely get patient name
            patient_name = 'Unknown'
            if record.patient and record.patient.user:
                patient_name = record.patient.user.get_full_name() or record.patient.user.username
            
            # Safely get doctor name
            doctor_name = 'Unknown'
            if record.doctor and record.doctor.user:
                doctor_name = f"Dr. {record.doctor.user.get_full_name() or record.doctor.user.username}"
            
            data.append({
                'id': record.id,
                'patient': patient_name,
                'patient_id': record.patient.id if record.patient else None,
                'doctor': doctor_name,
                'doctor_id': record.doctor.id if record.doctor else None,
                'record_type': record.record_type,
                'diagnosis': record.diagnosis,
                'medications': record.medications,
                'date': record.created_at.strftime('%Y-%m-%d'),
                'created_at': record.created_at
            })
        return Response(data)
    
    # GET single medical record
    if request.method == 'GET' and id:
        try:
            record = MedicalRecord.objects.get(id=id)
            patient_name = 'Unknown'
            if record.patient and record.patient.user:
                patient_name = record.patient.user.get_full_name() or record.patient.user.username
            
            doctor_name = 'Unknown'
            if record.doctor and record.doctor.user:
                doctor_name = f"Dr. {record.doctor.user.get_full_name() or record.doctor.user.username}"
            
            return Response({
                'id': record.id,
                'patient': patient_name,
                'patient_id': record.patient.id if record.patient else None,
                'doctor': doctor_name,
                'doctor_id': record.doctor.id if record.doctor else None,
                'record_type': record.record_type,
                'title': record.title,
                'description': record.description,
                'diagnosis': record.diagnosis,
                'medications': record.medications,
                'date': record.created_at.strftime('%Y-%m-%d'),
                'created_at': record.created_at
            })
        except MedicalRecord.DoesNotExist:
            return Response({'error': 'Medical record not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # POST - Create new medical record
    if request.method == 'POST':
        try:
            data = request.data
            print("=" * 50)
            print("Creating medical record with data:", data)
            
            # Get or create patient
            patient_name = data.get('patient', data.get('patient_name', ''))
            patient_email = data.get('patient_email', '')
            patient_phone = data.get('patient_phone', '')
            
            patient = None
            
            # Try to find existing patient by email
            if patient_email:
                try:
                    user_obj = User.objects.filter(email=patient_email).first()
                    if user_obj and hasattr(user_obj, 'patient_profile'):
                        patient = user_obj.patient_profile
                        print(f"Found existing patient by email: {patient.user.get_full_name()}")
                except Exception as e:
                    print(f"Error finding patient by email: {e}")
            
            # Try to find by phone
            if not patient and patient_phone:
                try:
                    user_obj = User.objects.filter(phone=patient_phone).first()
                    if user_obj and hasattr(user_obj, 'patient_profile'):
                        patient = user_obj.patient_profile
                        print(f"Found existing patient by phone: {patient.user.get_full_name()}")
                except Exception as e:
                    print(f"Error finding patient by phone: {e}")
            
            # Create new patient if not found
            if not patient and patient_name:
                print(f"Creating new patient: {patient_name}")
                if patient_email:
                    username = patient_email.split('@')[0]
                else:
                    username = patient_name.lower().replace(' ', '')[:30]
                
                base_username = username
                counter = 1
                while User.objects.filter(username=username).exists():
                    username = f"{base_username}{counter}"
                    counter += 1
                
                name_parts = patient_name.split()
                first_name = name_parts[0] if name_parts else ''
                last_name = ' '.join(name_parts[1:]) if len(name_parts) > 1 else ''
                
                try:
                    new_user = User.objects.create(
                        username=username,
                        email=patient_email or '',
                        first_name=first_name,
                        last_name=last_name,
                        role='patient',
                        phone=patient_phone or '',
                        password=make_password('patient123')
                    )
                    patient = Patient.objects.create(user=new_user)
                    print(f"Created new patient with ID: {patient.id}")
                except Exception as e:
                    print(f"Error creating patient: {e}")
                    return Response({'error': f'Failed to create patient: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)
            
            if not patient:
                return Response({'error': 'Patient information is required'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Get doctor
            doctor_name = data.get('doctor', data.get('doctor_name', ''))
            doctor = None
            
            # Try to find doctor by name
            if doctor_name:
                clean_name = doctor_name.replace('Dr. ', '').strip()
                name_parts = clean_name.split()
                
                if len(name_parts) >= 1:
                    first_name = name_parts[0]
                    last_name = ' '.join(name_parts[1:]) if len(name_parts) > 1 else ''
                    
                    try:
                        if last_name:
                            user_obj = User.objects.filter(
                                first_name__icontains=first_name,
                                last_name__icontains=last_name,
                                role='doctor'
                            ).first()
                        else:
                            user_obj = User.objects.filter(
                                first_name__icontains=first_name,
                                role='doctor'
                            ).first()
                        
                        if user_obj and hasattr(user_obj, 'doctor_profile'):
                            doctor = user_obj.doctor_profile
                            print(f"Found doctor: {doctor.user.get_full_name()}")
                    except Exception as e:
                        print(f"Error finding doctor by name: {e}")
            
            # If no doctor found, use first available doctor
            if not doctor:
                try:
                    doctor = Doctor.objects.first()
                    if doctor:
                        print(f"Using first available doctor: {doctor.user.get_full_name() if doctor.user else 'Unknown'}")
                except Exception as e:
                    print(f"Error getting first doctor: {e}")
            
            if not doctor:
                return Response({'error': 'No doctor available. Please add a doctor first.'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Get record_type
            record_type = data.get('record_type', data.get('type', 'prescription')).lower()
            
            # Create title and description from diagnosis and medications
            diagnosis_text = data.get('diagnosis', '')
            medications_text = data.get('medications', '')
            
            title = f"{record_type.capitalize()} - {diagnosis_text[:50]}" if diagnosis_text else f"{record_type.capitalize()} Record"
            description = f"Diagnosis: {diagnosis_text}\n\nMedications: {medications_text}" if medications_text else diagnosis_text
            
            # Create medical record
            try:
                record = MedicalRecord.objects.create(
                    patient=patient,
                    doctor=doctor,
                    record_type=record_type,
                    title=title,
                    description=description,
                    diagnosis=diagnosis_text,
                    medications=medications_text,
                    created_by=request.user
                )
                print(f"✅ Medical record created successfully with ID: {record.id}")
                print("=" * 50)
                
                return Response({
                    'id': record.id,
                    'message': 'Medical record created successfully'
                }, status=status.HTTP_201_CREATED)
            except Exception as e:
                print(f"Error creating medical record: {e}")
                return Response({'error': f'Failed to create medical record: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            print(f"❌ Error creating medical record: {str(e)}")
            import traceback
            traceback.print_exc()
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    # DELETE - Delete medical record (admin only)
    if request.method == 'DELETE' and id:
        if user.role != 'admin':
            return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)
        
        try:
            record = MedicalRecord.objects.get(id=id)
            record.delete()
            return Response({'message': 'Medical record deleted successfully'})
        except MedicalRecord.DoesNotExist:
            return Response({'error': 'Medical record not found'}, status=status.HTTP_404_NOT_FOUND)
    
    return Response({'error': 'Method not allowed'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)


# ==================== BILLING ENDPOINTS ====================

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def manage_bills(request):
    """Get all bills or create a new bill"""
    user = request.user
    
    if request.method == 'GET':
        # Admin and staff can see all bills
        if user.role in ['admin', 'staff']:
            bills = Billing.objects.all().select_related('patient', 'patient__user')
        elif user.role == 'doctor' and hasattr(user, 'doctor_profile'):
            # Doctors can see bills of their patients
            bills = Billing.objects.filter(patient__primary_doctor=user.doctor_profile).select_related('patient', 'patient__user')
        elif user.role == 'patient' and hasattr(user, 'patient_profile'):
            # Patients can see their own bills
            bills = Billing.objects.filter(patient=user.patient_profile).select_related('patient', 'patient__user')
        else:
            bills = Billing.objects.all().select_related('patient', 'patient__user')
        
        data = []
        for bill in bills:
            patient_name = 'Unknown'
            if bill.patient and bill.patient.user:
                patient_name = bill.patient.user.get_full_name()
            
            data.append({
                'id': bill.id,
                'invoice_number': bill.invoice_number,
                'patient': patient_name,
                'patient_id': bill.patient.id if bill.patient else None,
                'service_description': bill.description,
                'amount': float(bill.amount),
                'tax': float(bill.tax),
                'discount': float(bill.discount),
                'total_amount': float(bill.total_amount),
                'paid_amount': float(bill.paid_amount),
                'payment_status': bill.payment_status,
                'payment_method': bill.payment_method,
                'payment_date': bill.payment_date.strftime('%Y-%m-%d %H:%M:%S') if bill.payment_date else None,
                'due_date': bill.created_at.date().strftime('%Y-%m-%d') if bill.created_at else None,
                'created_at': bill.created_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        return Response(data, status=status.HTTP_200_OK)
    
    if request.method == 'POST':
        try:
            data = request.data
            print(f"📝 Creating new bill with data: {data}")
            
            # Get or create patient
            patient_name = data.get('patient', data.get('patient_name', ''))
            patient_email = data.get('patient_email', '')
            patient_phone = data.get('patient_phone', '')
            
            patient = None
            
            # Try to find existing patient by email
            if patient_email:
                try:
                    user_obj = User.objects.filter(email=patient_email).first()
                    if user_obj and hasattr(user_obj, 'patient_profile'):
                        patient = user_obj.patient_profile
                except:
                    pass
            
            # Try to find by phone
            if not patient and patient_phone:
                try:
                    user_obj = User.objects.filter(phone=patient_phone).first()
                    if user_obj and hasattr(user_obj, 'patient_profile'):
                        patient = user_obj.patient_profile
                except:
                    pass
            
            # Create new patient if not found
            if not patient and patient_name:
                if patient_email:
                    username = patient_email.split('@')[0]
                else:
                    username = patient_name.lower().replace(' ', '')[:30]
                
                base_username = username
                counter = 1
                while User.objects.filter(username=username).exists():
                    username = f"{base_username}{counter}"
                    counter += 1
                
                name_parts = patient_name.split()
                first_name = name_parts[0] if name_parts else ''
                last_name = ' '.join(name_parts[1:]) if len(name_parts) > 1 else ''
                
                new_user = User.objects.create(
                    username=username,
                    email=patient_email or '',
                    first_name=first_name,
                    last_name=last_name,
                    role='patient',
                    phone=patient_phone or '',
                    password=make_password('patient123')
                )
                patient = Patient.objects.create(user=new_user)
                print(f"Created new patient: {patient.user.get_full_name()}")
            
            if not patient:
                return Response({'error': 'Patient information is required'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Generate invoice number
            year = date.today().year
            count = Billing.objects.count() + 1
            invoice_number = f"INV-{year}-{count:04d}"
            
            amount = Decimal(str(data.get('amount', 0)))
            tax = Decimal(str(data.get('tax', 0)))
            discount = Decimal(str(data.get('discount', 0)))
            total_amount = amount + tax - discount
            
            bill = Billing.objects.create(
                patient=patient,
                invoice_number=invoice_number,
                description=data.get('service_description', data.get('service', 'General Consultation')),
                amount=amount,
                tax=tax,
                discount=discount,
                total_amount=total_amount,
                paid_amount=Decimal('0'),
                payment_status='pending'
            )
            
            print(f"✅ Bill created successfully: {bill.invoice_number}")
            
            return Response({
                'id': bill.id,
                'invoice_number': bill.invoice_number,
                'message': 'Invoice created successfully'
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            print(f"❌ Error creating bill: {str(e)}")
            import traceback
            traceback.print_exc()
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def record_payment(request):
    """Record a payment for an invoice"""
    try:
        data = request.data
        print(f"📝 Recording payment with data: {data}")
        
        invoice_number = data.get('invoice_number')
        payment_method = data.get('payment_method')
        amount_paid = float(data.get('amount', 0))
        
        if not invoice_number or not payment_method or amount_paid <= 0:
            return Response({'error': 'Invoice number, payment method, and valid amount are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Find the bill
        try:
            bill = Billing.objects.get(invoice_number=invoice_number)
        except Billing.DoesNotExist:
            return Response({'error': f'Invoice {invoice_number} not found'}, status=status.HTTP_404_NOT_FOUND)
        
        if bill.payment_status == 'paid':
            return Response({'error': 'Invoice is already fully paid'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Convert values for calculation
        current_paid = float(bill.paid_amount)
        new_paid_amount = current_paid + amount_paid
        total_amount = float(bill.total_amount)
        
        if new_paid_amount >= total_amount:
            bill.payment_status = 'paid'
            bill.paid_amount = Decimal(str(total_amount))
        else:
            bill.payment_status = 'partial'
            bill.paid_amount = Decimal(str(new_paid_amount))
        
        bill.payment_method = payment_method
        bill.payment_date = timezone.now()
        bill.save()
        
        print(f"✅ Payment recorded for {invoice_number}")
        
        return Response({
            'success': True,
            'message': f'Payment of ₹{amount_paid} recorded successfully',
            'invoice_number': invoice_number,
            'remaining_balance': float(total_amount - new_paid_amount)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        print(f"❌ Error recording payment: {str(e)}")
        import traceback
        traceback.print_exc()
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_bill_detail(request, id):
    """Get single bill details"""
    try:
        bill = Billing.objects.get(id=id)
        patient_name = 'Unknown'
        if bill.patient and bill.patient.user:
            patient_name = bill.patient.user.get_full_name()
        
        return Response({
            'id': bill.id,
            'invoice_number': bill.invoice_number,
            'patient': patient_name,
            'patient_id': bill.patient.id if bill.patient else None,
            'description': bill.description,
            'amount': float(bill.amount),
            'tax': float(bill.tax),
            'discount': float(bill.discount),
            'total_amount': float(bill.total_amount),
            'paid_amount': float(bill.paid_amount),
            'payment_status': bill.payment_status,
            'payment_method': bill.payment_method,
            'payment_date': bill.payment_date.strftime('%Y-%m-%d %H:%M:%S') if bill.payment_date else None,
            'created_at': bill.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }, status=status.HTTP_200_OK)
    except Billing.DoesNotExist:
        return Response({'error': 'Bill not found'}, status=status.HTTP_404_NOT_FOUND)

