// API Configuration
const API_BASE_URL = 'http://127.0.0.1:8000/api';
let accessToken = localStorage.getItem('access_token');

const api = {
    // Test connection
    test: async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/test/`);
            return await response.json();
        } catch (error) {
            return { error: 'Connection failed' };
        }
    },

    // Authentication - Login
    login: async (username, password) => {
        try {
            const response = await fetch(`${API_BASE_URL}/token/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });
            const data = await response.json();
            if (response.ok) {
                localStorage.setItem('access_token', data.access);
                localStorage.setItem('refresh_token', data.refresh);
                accessToken = data.access;
                
                // Get user info and store role
                const userInfo = await api.getCurrentUser();
                localStorage.setItem('user', JSON.stringify(userInfo));
                sessionStorage.setItem('userRole', userInfo.role);
                sessionStorage.setItem('username', username);
                
                return { success: true, user: userInfo };
            }
            return { success: false, error: data.detail || 'Invalid credentials' };
        } catch (error) {
            return { success: false, error: 'Connection error' };
        }
    },

    // Get current user info
    getCurrentUser: async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/me/`, {
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            return await response.json();
        } catch (error) {
            return { error: 'Failed to get user info' };
        }
    },

    // Logout
    logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    sessionStorage.removeItem('userRole');
    sessionStorage.removeItem('username');
    sessionStorage.removeItem('currentDoctorId');
    accessToken = null;
    window.location.href = '/login.html';
},
    // Dashboard
    getDashboardStats: async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/dashboard/stats/`, {
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            return await response.json();
        } catch (error) {
            return { error: 'Failed to load stats' };
        }
    },

    // Doctors
    getDoctors: async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/doctors/`, {
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            return await response.json();
        } catch (error) {
            return [];
        }
    },

    getDoctor: async (id) => {
        try {
            const response = await fetch(`${API_BASE_URL}/doctors/${id}/`, {
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            return await response.json();
        } catch (error) {
            return { error: 'Doctor not found' };
        }
    },

    createDoctor: async (doctorData) => {
        try {
            const response = await fetch(`${API_BASE_URL}/doctors/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${accessToken}`
                },
                body: JSON.stringify(doctorData)
            });
            return await response.json();
        } catch (error) {
            return { error: 'Failed to create doctor' };
        }
    },

    updateDoctor: async (id, doctorData) => {
        try {
            const response = await fetch(`${API_BASE_URL}/doctors/${id}/`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${accessToken}`
                },
                body: JSON.stringify(doctorData)
            });
            return await response.json();
        } catch (error) {
            return { error: 'Failed to update doctor' };
        }
    },

    deleteDoctor: async (id) => {
        try {
            const response = await fetch(`${API_BASE_URL}/doctors/${id}/`, {
                method: 'DELETE',
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            return response.ok;
        } catch (error) {
            return false;
        }
    },

    // Patients
    getPatients: async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/patients/`, {
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            return await response.json();
        } catch (error) {
            return [];
        }
    },

    getPatient: async (id) => {
        try {
            const response = await fetch(`${API_BASE_URL}/patients/${id}/`, {
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            return await response.json();
        } catch (error) {
            return { error: 'Patient not found' };
        }
    },

    createPatient: async (patientData) => {
        try {
            const response = await fetch(`${API_BASE_URL}/patients/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${accessToken}`
                },
                body: JSON.stringify(patientData)
            });
            return await response.json();
        } catch (error) {
            return { error: 'Failed to create patient' };
        }
    },

    // Appointments
    getAppointments: async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/appointments/`, {
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            return await response.json();
        } catch (error) {
            return [];
        }
    },

    createAppointment: async (appointmentData) => {
        try {
            const response = await fetch(`${API_BASE_URL}/appointments/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${accessToken}`
                },
                body: JSON.stringify(appointmentData)
            });
            return await response.json();
        } catch (error) {
            return { error: 'Failed to create appointment' };
        }
    },

    updateAppointment: async (id, data) => {
        try {
            const response = await fetch(`${API_BASE_URL}/appointments/${id}/`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${accessToken}`
                },
                body: JSON.stringify(data)
            });
            return await response.json();
        } catch (error) {
            return { error: 'Failed to update appointment' };
        }
    },

    deleteAppointment: async (id) => {
        try {
            const response = await fetch(`${API_BASE_URL}/appointments/${id}/`, {
                method: 'DELETE',
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            return response.ok;
        } catch (error) {
            return false;
        }
    },

    sendReminder: async (id) => {
        try {
            const response = await fetch(`${API_BASE_URL}/appointments/${id}/send_reminder/`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            return await response.json();
        } catch (error) {
            return { error: 'Failed to send reminder' };
        }
    },

    // Medical Records
    getMedicalRecords: async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/medical-records/`, {
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            return await response.json();
        } catch (error) {
            return [];
        }
    },

    uploadMedicalRecord: async (formData) => {
        try {
            const response = await fetch(`${API_BASE_URL}/medical-records/`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${accessToken}` },
                body: formData
            });
            return await response.json();
        } catch (error) {
            return { error: 'Failed to upload record' };
        }
    },

    // Billing
    getBills: async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/billing/`, {
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            return await response.json();
        } catch (error) {
            return [];
        }
    },

    createBill: async (billData) => {
        try {
            const response = await fetch(`${API_BASE_URL}/billing/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${accessToken}`
                },
                body: JSON.stringify(billData)
            });
            return await response.json();
        } catch (error) {
            return { error: 'Failed to create bill' };
        }
    },

    processPayment: async (id, amount, method) => {
        try {
            const response = await fetch(`${API_BASE_URL}/billing/${id}/process_payment/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${accessToken}`
                },
                body: JSON.stringify({ amount, payment_method: method })
            });
            return await response.json();
        } catch (error) {
            return { error: 'Failed to process payment' };
        }
    },

    // Notifications
    getNotifications: async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/notifications/`, {
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            return await response.json();
        } catch (error) {
            return [];
        }
    },

    markNotificationRead: async (id) => {
        try {
            const response = await fetch(`${API_BASE_URL}/notifications/${id}/mark_read/`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${accessToken}` }
            });
            return await response.json();
        } catch (error) {
            return { error: 'Failed to mark as read' };
        }
    },

    // Token refresh
    refreshToken: async () => {
        const refresh = localStorage.getItem('refresh_token');
        if (!refresh) return false;
        
        try {
            const response = await fetch(`${API_BASE_URL}/token/refresh/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ refresh })
            });
            const data = await response.json();
            if (response.ok) {
                localStorage.setItem('access_token', data.access);
                accessToken = data.access;
                return true;
            }
            return false;
        } catch {
            return false;
        }
    },

    // Register new user
    register: async (userData) => {
        try {
            const response = await fetch(`${API_BASE_URL}/register/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(userData)
            });
            return await response.json();
        } catch (error) {
            return { error: 'Registration failed' };
        }
    }
};

// Auto-refresh token every 55 minutes
setInterval(async () => {
    if (accessToken) {
        await api.refreshToken();
    }
}, 55 * 60 * 1000);

// Check authentication on page load
function checkAuth() {
    const token = localStorage.getItem('access_token');
    const publicPages = ['/login.html', '/register.html', '/index.html', '/'];
    const currentPage = window.location.pathname;
    const userData = JSON.parse(localStorage.getItem('user') || '{}');
    const userRole = sessionStorage.getItem('userRole') || localStorage.getItem('userRole') || userData.role;
    const isAdmin = localStorage.getItem('isAdmin') === 'true' || sessionStorage.getItem('isAdminLoggedIn') === 'true' || userRole === 'admin';
    
    // Allow the demo admin login to access admin pages without an API token.
    if (currentPage.includes('admin.html') && isAdmin) {
        return;
    }

    // If no token and not on a public page, redirect to login.
    if (!token && !publicPages.includes(currentPage)) {
        window.location.href = '/login.html';
    }
    
    // If token exists, verify role matches the page
    if (token && !publicPages.includes(currentPage)) {
        const page = currentPage;
        
        // Admin pages
        if (page.includes('admin.html') && userRole !== 'admin') {
            if (userRole === 'doctor') window.location.href = '/dashboard.html';
            else if (userRole === 'staff') window.location.href = '/home.html';
            else window.location.href = '/login.html';
        }
        // Doctor pages
        else if (page.includes('dashboard.html') && userRole === 'admin') {
            window.location.href = '/admin.html';
        }
        else if (page.includes('dashboard.html') && userRole === 'staff') {
            window.location.href = '/home.html';
        }
        // Staff pages
        else if (page.includes('home.html') && userRole === 'admin') {
            window.location.href = '/admin.html';
        }
        else if (page.includes('home.html') && userRole === 'doctor') {
            window.location.href = '/dashboard.html';
        }
    }
}

// Run auth check
checkAuth();
