# Portal-Based Authentication Implementation

## Overview

This document provides implementation details for the portal-based authentication system with separate entry points for students and staff.

## Portal Entry Points

### URL Structure

#### Student Portal
```
https://example.institution.com/student
https://example.institution.com/student/login
https://example.institution.com/student/dashboard
https://example.institution.com/student/courses
https://example.institution.com/student/grades
https://example.institution.com/student/assignments
```

#### Staff Portal
```
https://example.institution.com/staff
https://example.institution.com/staff/login
https://example.institution.com/staff/dashboard
https://example.institution.com/staff/courses
https://example.institution.com/staff/students
https://example.institution.com/staff/grades
```

## Login View Implementation

### Django Login View

```python
from django.views import View
from django.http import JsonResponse
from django.contrib.auth import authenticate
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
from datetime import datetime

@method_decorator(csrf_exempt, name='dispatch')
class LoginView(View):
    """Handle user login with entry point validation."""
    
    def post(self, request, portal):
        """Process login request for specific portal.
        
        Args:
            request: HTTP request
            portal: Entry point ('student', 'staff', 'admin')
        """
        try:
            data = json.loads(request.body)
            email = data.get('email')
            password = data.get('password')
            
            # Validate input
            if not email or not password:
                return JsonResponse(
                    {'error': 'Email and password required'},
                    status=400
                )
            
            # Validate portal parameter
            if portal not in ['student', 'staff', 'admin']:
                return JsonResponse(
                    {'error': 'Invalid portal'},
                    status=400
                )
            
            # Authenticate user
            user = authenticate(email=email, password=password)
            
            if not user:
                log_failed_login(email, portal, request)
                return JsonResponse(
                    {'error': 'Invalid credentials'},
                    status=401
                )
            
            # Check if user account is active
            if not user.is_active:
                return JsonResponse(
                    {'error': 'Account is inactive'},
                    status=403
                )
            
            # Validate entry point against user role
            if not validate_entry_point(user, portal):
                log_security_event(
                    user_uuid=str(user.uuid),
                    event='invalid_entry_point',
                    details={
                        'attempted_portal': portal,
                        'user_roles': [r.name for r in user.roles.all()],
                        'ip_address': get_client_ip(request)
                    }
                )
                return JsonResponse(
                    {'error': 'Access denied: Invalid portal for user role'},
                    status=403
                )
            
            # Create session
            session_id = create_session(
                user_uuid=str(user.uuid),
                entry_point=portal,
                session_data={
                    'ip_address': get_client_ip(request),
                    'user_agent': request.META.get('HTTP_USER_AGENT'),
                    'login_time': datetime.utcnow().isoformat()
                }
            )
            
            # Generate JWT token
            token = generate_jwt_token(user, session_id, portal)
            
            # Log successful login
            log_user_action(
                user_uuid=str(user.uuid),
                session_id=session_id,
                entry_point=portal,
                action='login',
                request=request,
                status_code=200
            )
            
            # Update last login timestamp
            user.last_login = datetime.utcnow()
            user.save(update_fields=['last_login'])
            
            # Prepare response
            response_data = {
                'token': token,
                'user': {
                    'uuid': str(user.uuid),
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'roles': [role.name for role in user.roles.all()]
                },
                'entry_point': portal,
                'expires_in': 3600,
                'redirect_url': f'/{portal}/dashboard'
            }
            
            response = JsonResponse(response_data)
            
            # Set token in httpOnly cookie
            response.set_cookie(
                'jwt_token',
                token,
                httponly=True,
                secure=True,  # Only over HTTPS
                samesite='Strict',
                max_age=3600,
                path=f'/{portal}'  # Scope cookie to portal
            )
            
            return response
            
        except json.JSONDecodeError:
            return JsonResponse(
                {'error': 'Invalid JSON'},
                status=400
            )
        except Exception as e:
            log_error('login_error', str(e), {
                'portal': portal,
                'email': email if 'email' in locals() else None
            })
            return JsonResponse(
                {'error': 'An error occurred during login'},
                status=500
            )
```

## Entry Point Validation

### Role-to-Portal Mapping

```python
def validate_entry_point(user, entry_point):
    """Validate that user is accessing appropriate portal.
    
    Args:
        user: User object
        entry_point: Portal being accessed ('student', 'staff', 'admin')
    
    Returns:
        bool: True if valid, False otherwise
    """
    user_roles = [role.name for role in user.roles.all()]
    
    # Define valid entry points for each role
    role_entry_points = {
        'student': ['student'],
        'instructor': ['staff'],
        'teaching_assistant': ['staff'],
        'staff': ['staff'],
        'program_admin': ['staff', 'admin'],
        'system_admin': ['staff', 'admin']
    }
    
    # Check if any user role allows this entry point
    for role in user_roles:
        allowed_portals = role_entry_points.get(role, [])
        if entry_point in allowed_portals:
            return True
    
    return False
```

## Frontend Integration

### Student Login Page (React)

```jsx
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

const StudentLogin = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const response = await fetch('/api/v1/auth/login/student', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
        credentials: 'include', // Include cookies
      });

      const data = await response.json();

      if (!response.ok) {
        setError(data.error || 'Login failed');
        setLoading(false);
        return;
      }

      // Store token in localStorage as backup
      localStorage.setItem('jwt_token', data.token);
      localStorage.setItem('user_uuid', data.user.uuid);
      localStorage.setItem('entry_point', data.entry_point);

      // Redirect to dashboard
      navigate(data.redirect_url || '/student/dashboard');
    } catch (err) {
      setError('Network error. Please try again.');
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <h1>Student Portal Login</h1>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="email">Email</label>
          <input
            type="email"
            id="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            autoComplete="email"
            aria-required="true"
          />
        </div>
        <div className="form-group">
          <label htmlFor="password">Password</label>
          <input
            type="password"
            id="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            autoComplete="current-password"
            aria-required="true"
          />
        </div>
        {error && (
          <div className="error-message" role="alert">
            {error}
          </div>
        )}
        <button type="submit" disabled={loading}>
          {loading ? 'Logging in...' : 'Login'}
        </button>
      </form>
    </div>
  );
};

export default StudentLogin;
```

### Staff Login Page (React)

```jsx
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

const StaffLogin = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const response = await fetch('/api/v1/auth/login/staff', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
        credentials: 'include',
      });

      const data = await response.json();

      if (!response.ok) {
        setError(data.error || 'Login failed');
        setLoading(false);
        return;
      }

      localStorage.setItem('jwt_token', data.token);
      localStorage.setItem('user_uuid', data.user.uuid);
      localStorage.setItem('entry_point', data.entry_point);

      navigate(data.redirect_url || '/staff/dashboard');
    } catch (err) {
      setError('Network error. Please try again.');
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <h1>Staff Portal Login</h1>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="email">Email</label>
          <input
            type="email"
            id="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            autoComplete="email"
            aria-required="true"
          />
        </div>
        <div className="form-group">
          <label htmlFor="password">Password</label>
          <input
            type="password"
            id="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            autoComplete="current-password"
            aria-required="true"
          />
        </div>
        {error && (
          <div className="error-message" role="alert">
            {error}
          </div>
        )}
        <button type="submit" disabled={loading}>
          {loading ? 'Logging in...' : 'Login'}
        </button>
      </form>
    </div>
  );
};

export default StaffLogin;
```

## API Client with Entry Point Validation

### Axios Interceptor

```javascript
import axios from 'axios';

// Create axios instance
const apiClient = axios.create({
  baseURL: '/api/v1',
  withCredentials: true,
});

// Request interceptor to add token and validate entry point
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('jwt_token');
    const entryPoint = localStorage.getItem('entry_point');
    
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    // Validate request path matches entry point
    if (entryPoint && config.url) {
      const requestPath = config.url.startsWith('/') ? config.url : `/${config.url}`;
      
      // Check if request is for correct portal
      if (!requestPath.startsWith(`/${entryPoint}`) && 
          !requestPath.startsWith('/api/')) {
        console.warn('Request path does not match entry point');
      }
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle token renewal
apiClient.interceptors.response.use(
  (response) => {
    // Check if token was renewed
    const tokenRenewed = response.headers['x-token-renewed'];
    
    if (tokenRenewed === 'true') {
      console.log('Token automatically renewed');
      // Token is in httpOnly cookie, no action needed
    }
    
    return response;
  },
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('jwt_token');
      localStorage.removeItem('user_uuid');
      localStorage.removeItem('entry_point');
      
      const entryPoint = localStorage.getItem('entry_point') || 'student';
      window.location.href = `/${entryPoint}/login`;
    } else if (error.response?.status === 403) {
      // Access denied (wrong portal)
      console.error('Access denied: Invalid portal access');
    }
    
    return Promise.reject(error);
  }
);

export default apiClient;
```

## URL Routing Configuration

### Django URLs

```python
from django.urls import path
from .views import LoginView, LogoutView

urlpatterns = [
    # Student portal authentication
    path('api/v1/auth/login/student', LoginView.as_view(), {'portal': 'student'}),
    path('api/v1/auth/logout/student', LogoutView.as_view(), {'portal': 'student'}),
    
    # Staff portal authentication
    path('api/v1/auth/login/staff', LoginView.as_view(), {'portal': 'staff'}),
    path('api/v1/auth/logout/staff', LogoutView.as_view(), {'portal': 'staff'}),
    
    # Admin portal authentication (optional)
    path('api/v1/auth/login/admin', LoginView.as_view(), {'portal': 'admin'}),
    path('api/v1/auth/logout/admin', LogoutView.as_view(), {'portal': 'admin'}),
]
```

### React Router

```jsx
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import StudentLogin from './pages/StudentLogin';
import StaffLogin from './pages/StaffLogin';
import StudentDashboard from './pages/StudentDashboard';
import StaffDashboard from './pages/StaffDashboard';
import ProtectedRoute from './components/ProtectedRoute';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Public routes */}
        <Route path="/" element={<Navigate to="/student/login" />} />
        <Route path="/student/login" element={<StudentLogin />} />
        <Route path="/staff/login" element={<StaffLogin />} />
        
        {/* Protected student routes */}
        <Route
          path="/student/dashboard"
          element={
            <ProtectedRoute entryPoint="student">
              <StudentDashboard />
            </ProtectedRoute>
          }
        />
        
        {/* Protected staff routes */}
        <Route
          path="/staff/dashboard"
          element={
            <ProtectedRoute entryPoint="staff">
              <StaffDashboard />
            </ProtectedRoute>
          }
        />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
```

### Protected Route Component

```jsx
import React from 'react';
import { Navigate } from 'react-router-dom';

const ProtectedRoute = ({ children, entryPoint }) => {
  const token = localStorage.getItem('jwt_token');
  const userEntryPoint = localStorage.getItem('entry_point');
  
  // Check if user is authenticated
  if (!token) {
    return <Navigate to={`/${entryPoint}/login`} />;
  }
  
  // Check if user is accessing correct portal
  if (userEntryPoint !== entryPoint) {
    console.error('Entry point mismatch');
    return <Navigate to={`/${userEntryPoint}/dashboard`} />;
  }
  
  return children;
};

export default ProtectedRoute;
```

## Security Considerations

### Cookie Scoping

Cookies are scoped to specific portals to prevent cross-portal access:

```python
# Student portal cookie
response.set_cookie(
    'jwt_token',
    token,
    path='/student',  # Only accessible under /student/*
    httponly=True,
    secure=True,
    samesite='Strict'
)

# Staff portal cookie
response.set_cookie(
    'jwt_token',
    token,
    path='/staff',  # Only accessible under /staff/*
    httponly=True,
    secure=True,
    samesite='Strict'
)
```

### NGINX Configuration

```nginx
server {
    listen 443 ssl http2;
    server_name example.institution.com;
    
    # Student portal
    location /student {
        proxy_pass http://frontend:3000;
        proxy_set_header X-Entry-Point student;
    }
    
    # Staff portal
    location /staff {
        proxy_pass http://frontend:3000;
        proxy_set_header X-Entry-Point staff;
    }
    
    # API endpoints
    location /api {
        proxy_pass http://backend:8000;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

## Testing

### Unit Tests

```python
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
import json

User = get_user_model()

class PortalAuthenticationTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.student = User.objects.create_user(
            email='student@example.edu',
            password='testpass123'
        )
        self.student.roles.add(Role.objects.get(name='student'))
        
        self.instructor = User.objects.create_user(
            email='instructor@example.edu',
            password='testpass123'
        )
        self.instructor.roles.add(Role.objects.get(name='instructor'))
    
    def test_student_login_success(self):
        """Test successful student login."""
        response = self.client.post(
            '/api/v1/auth/login/student',
            json.dumps({
                'email': 'student@example.edu',
                'password': 'testpass123'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('token', data)
        self.assertEqual(data['entry_point'], 'student')
    
    def test_student_cannot_access_staff_portal(self):
        """Test that student cannot login to staff portal."""
        response = self.client.post(
            '/api/v1/auth/login/staff',
            json.dumps({
                'email': 'student@example.edu',
                'password': 'testpass123'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 403)
        data = response.json()
        self.assertIn('Access denied', data['error'])
    
    def test_instructor_can_access_staff_portal(self):
        """Test that instructor can login to staff portal."""
        response = self.client.post(
            '/api/v1/auth/login/staff',
            json.dumps({
                'email': 'instructor@example.edu',
                'password': 'testpass123'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['entry_point'], 'staff')
```

## References

- [JWT Best Practices](https://tools.ietf.org/html/rfc7519)
- [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [Django Authentication](https://docs.djangoproject.com/en/stable/topics/auth/)
- [React Router](https://reactrouter.com/)
