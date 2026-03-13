# Authentication and User Tracking Specification

## Overview

This document specifies the authentication and user tracking requirements for Simple LMS, ensuring complete traceability of user actions from registration/login through logout while maintaining security and compliance.

## Requirements

### Functional Requirements

#### FR-1: Universal User Identification
- Each user must be assigned a Universal Unique Identifier (UUID v4)
- UUID must be generated at user registration or first login
- UUID must persist throughout the user's lifetime in the system
- UUID must be immutable and never reused

#### FR-2: JWT Token Authentication
- System must issue JWT tokens upon successful authentication
- JWT tokens must expire after 1 hour (3600 seconds)
- JWT tokens must include user UUID in claims
- JWT tokens must include entry point (portal) in claims
- JWT tokens must be signed using secure algorithm (RS256 or HS256)

#### FR-3: Automatic Token Renewal
- System must automatically renew JWT tokens for active sessions
- Token renewal must occur within the last 5 minutes of token validity
- Renewed tokens must maintain the same UUID
- Renewal must be transparent to the user

#### FR-4: Session Tracking
- System must track complete user session from login to logout
- All user actions must be logged with UUID correlation
- Session must include unique session_id in addition to UUID
- Session must track entry point (portal) used for login
- Session state must be maintained server-side

#### FR-6: Role-Based Entry Points
- Students must access system via `/student` portal
- Staff must access system via `/staff` portal
- Entry point must be validated against user role
- Entry point must be tracked in JWT token and audit logs
- Cross-portal access must be prevented or logged

#### FR-7: Account Type Classification
- System must support three account types: standard, service, and test
- Account type must be assigned at account creation
- Account type must be included in JWT token claims
- Service accounts must be identifiable for audit and monitoring purposes
- Test accounts must be clearly marked to prevent confusion with production data
- Account type must be tracked in all audit logs

#### FR-5: Logout and Token Revocation
- System must immediately revoke tokens upon logout
- Revoked tokens must be blacklisted until expiration
- Logout must clear all session data
- Logout must be logged with UUID

### Non-Functional Requirements

#### NFR-1: Security
- JWT tokens must be transmitted only over HTTPS
- Tokens must be stored securely (httpOnly, secure cookies)
- Token signing keys must be rotated regularly
- Failed authentication attempts must be rate-limited

#### NFR-2: Performance
- Token validation must complete in < 10ms
- Token renewal must not interrupt user experience
- UUID lookup must be indexed for fast retrieval
- Session data must be cached for performance

#### NFR-3: Compliance
- All user tracking must comply with FERPA requirements
- Audit logs must be tamper-proof
- User data must be encrypted at rest and in transit
- Retention policies must be enforced

#### NFR-4: Scalability
- System must support 10,000+ concurrent sessions
- Token validation must be stateless where possible
- Session storage must be horizontally scalable
- UUID generation must be collision-resistant

## Technical Design

### UUID Implementation

#### UUID Generation
```python
import uuid

def generate_user_uuid():
    """Generate a unique UUID v4 for user identification."""
    return str(uuid.uuid4())
```

#### Database Schema
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    uuid UUID UNIQUE NOT NULL DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    account_type VARCHAR(20) DEFAULT 'standard' CHECK (account_type IN ('standard', 'service', 'test')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE INDEX idx_users_uuid ON users(uuid);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_account_type ON users(account_type);

COMMENT ON COLUMN users.account_type IS 'Account type: standard (regular user), service (automated/API), test (testing purposes)';
```

### JWT Token Structure

#### Token Claims
```json
{
  "user_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": 12345,
  "email": "student@example.edu",
  "roles": ["student"],
  "permissions": ["read:courses", "write:assignments"],
  "session_id": "sess_abc123def456",
  "entry_point": "student",
  "account_type": "standard",
  "iat": 1710241800,
  "exp": 1710245400,
  "iss": "simple-lms",
  "aud": "simple-lms-api"
}
```

**Entry Point Values:**
- `student` - Student portal access via `/student`
- `staff` - Staff portal access via `/staff`
- `admin` - Administrative portal access (if separate)

**Account Type Values:**
- `standard` - Regular user account (students, staff, instructors)
- `service` - Service/automated account for API integrations and automated processes
- `test` - Test account for testing and development purposes

#### Token Generation (Django)
```python
import jwt
from datetime import datetime, timedelta
from django.conf import settings

def generate_jwt_token(user, session_id, entry_point):
    """Generate JWT token for authenticated user.
    
    Args:
        user: User object
        session_id: Unique session identifier
        entry_point: Portal used for login ('student', 'staff', 'admin')
    """
    payload = {
        'user_uuid': str(user.uuid),
        'user_id': user.id,
        'email': user.email,
        'roles': [role.name for role in user.roles.all()],
        'permissions': get_user_permissions(user),
        'session_id': session_id,
        'entry_point': entry_point,
        'account_type': user.account_type,
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(hours=1),
        'iss': 'simple-lms',
        'aud': 'simple-lms-api'
    }
    
    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm='HS256'
    )
    
    return token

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
        'staff': ['staff'],
        'admin': ['staff', 'admin'],
        'system_admin': ['staff', 'admin']
    }
    
    # Check if any user role allows this entry point
    for role in user_roles:
        if entry_point in role_entry_points.get(role, []):
            return True
    
    return False
```

#### Token Validation
```python
def validate_jwt_token(token):
    """Validate and decode JWT token."""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=['HS256'],
            audience='simple-lms-api',
            issuer='simple-lms'
        )
        
        # Check if token is blacklisted
        if is_token_blacklisted(payload['session_id']):
            raise jwt.InvalidTokenError('Token has been revoked')
        
        return payload
    except jwt.ExpiredSignatureError:
        raise AuthenticationError('Token has expired')
    except jwt.InvalidTokenError as e:
        raise AuthenticationError(f'Invalid token: {str(e)}')
```

### Session Management

#### Session Storage (Redis)
```python
import redis
import json
from datetime import timedelta

redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=settings.REDIS_SESSION_DB
)

def create_session(user_uuid, entry_point, session_data):
    """Create a new user session.
    
    Args:
        user_uuid: User's unique identifier
        entry_point: Portal used for login ('student', 'staff', 'admin')
        session_data: Additional session data
    """
    session_id = f"sess_{uuid.uuid4().hex}"
    
    session_data.update({
        'user_uuid': user_uuid,
        'entry_point': entry_point,
        'created_at': datetime.utcnow().isoformat(),
        'last_activity': datetime.utcnow().isoformat()
    })
    
    redis_client.setex(
        f"session:{session_id}",
        timedelta(hours=2),  # Session timeout
        json.dumps(session_data)
    )
    
    return session_id

def update_session_activity(session_id):
    """Update last activity timestamp for session."""
    session_key = f"session:{session_id}"
    session_data = redis_client.get(session_key)
    
    if session_data:
        data = json.loads(session_data)
        data['last_activity'] = datetime.utcnow().isoformat()
        redis_client.setex(
            session_key,
            timedelta(hours=2),
            json.dumps(data)
        )
        return True
    return False

def destroy_session(session_id):
    """Destroy user session on logout."""
    redis_client.delete(f"session:{session_id}")
    blacklist_token(session_id)
```

### Token Renewal

#### Automatic Renewal Middleware
```python
from django.utils.deprecation import MiddlewareMixin
from datetime import datetime, timedelta

class TokenRenewalMiddleware(MiddlewareMixin):
    """Automatically renew JWT tokens for active sessions."""
    
    RENEWAL_WINDOW = 300  # 5 minutes in seconds
    
    def process_request(self, request):
        """Check if token needs renewal."""
        token = self.get_token_from_request(request)
        
        if not token:
            return None
        
        try:
            payload = validate_jwt_token(token)
            exp_timestamp = payload['exp']
            current_timestamp = datetime.utcnow().timestamp()
            
            # Check if token is in renewal window
            time_until_expiry = exp_timestamp - current_timestamp
            
            if 0 < time_until_expiry <= self.RENEWAL_WINDOW:
                # Check if session is still active
                if is_session_active(payload['session_id']):
                    # Generate new token with same entry point
                    user = get_user_by_uuid(payload['user_uuid'])
                    new_token = generate_jwt_token(
                        user, 
                        payload['session_id'],
                        payload['entry_point']
                    )
                    
                    # Set new token in response
                    request.renewed_token = new_token
                    
                    # Update session activity
                    update_session_activity(payload['session_id'])
        
        except AuthenticationError:
            pass  # Let authentication middleware handle invalid tokens
        
        return None
    
    def process_response(self, request, response):
        """Add renewed token to response."""
        if hasattr(request, 'renewed_token'):
            response.set_cookie(
                'jwt_token',
                request.renewed_token,
                httponly=True,
                secure=True,
                samesite='Strict',
                max_age=3600
            )
            response['X-Token-Renewed'] = 'true'
        
        return response
```

### Entry Point Validation

#### Entry Point Validation Middleware
```python
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin

class EntryPointValidationMiddleware(MiddlewareMixin):
    """Validate that users access appropriate portal based on their role."""
    
    def process_request(self, request):
        """Validate entry point against token and request path."""
        # Skip validation for public endpoints
        if self.is_public_endpoint(request.path):
            return None
        
        token = self.get_token_from_request(request)
        
        if not token:
            return JsonResponse(
                {'error': 'Authentication required'},
                status=401
            )
        
        try:
            payload = validate_jwt_token(token)
            token_entry_point = payload.get('entry_point')
            
            # Extract entry point from request path
            request_entry_point = self.extract_entry_point(request.path)
            
            # Validate entry point matches
            if request_entry_point and token_entry_point != request_entry_point:
                log_security_event(
                    user_uuid=payload['user_uuid'],
                    event='entry_point_mismatch',
                    details={
                        'token_entry_point': token_entry_point,
                        'request_entry_point': request_entry_point,
                        'path': request.path
                    }
                )
                
                return JsonResponse(
                    {'error': 'Access denied: Invalid portal access'},
                    status=403
                )
            
            # Store entry point in request for use by views
            request.entry_point = token_entry_point
            request.user_uuid = payload['user_uuid']
            
        except AuthenticationError as e:
            return JsonResponse(
                {'error': str(e)},
                status=401
            )
        
        return None
    
    def extract_entry_point(self, path):
        """Extract entry point from request path."""
        if path.startswith('/student'):
            return 'student'
        elif path.startswith('/staff'):
            return 'staff'
        elif path.startswith('/admin'):
            return 'admin'
        return None
    
    def is_public_endpoint(self, path):
        """Check if endpoint is public (no authentication required)."""
        public_paths = [
            '/api/v1/auth/login',
            '/api/v1/health',
            '/static/',
            '/media/'
        ]
        return any(path.startswith(p) for p in public_paths)
    
    def get_token_from_request(self, request):
        """Extract JWT token from request."""
        # Try cookie first
        token = request.COOKIES.get('jwt_token')
        if token:
            return token
        
        # Try Authorization header
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if auth_header.startswith('Bearer '):
            return auth_header[7:]
        
        return None
```

### Audit Logging

#### Audit Log Schema
```sql
CREATE TABLE audit_logs (
    id BIGSERIAL PRIMARY KEY,
    user_uuid UUID NOT NULL,
    session_id VARCHAR(100),
    entry_point VARCHAR(20),
    account_type VARCHAR(20),
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(50),
    resource_id VARCHAR(100),
    is_test_data BOOLEAN DEFAULT FALSE,
    ip_address INET,
    user_agent TEXT,
    request_method VARCHAR(10),
    request_path TEXT,
    status_code INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_logs_user_uuid ON audit_logs(user_uuid);
CREATE INDEX idx_audit_logs_session_id ON audit_logs(session_id);
CREATE INDEX idx_audit_logs_entry_point ON audit_logs(entry_point);
CREATE INDEX idx_audit_logs_account_type ON audit_logs(account_type);
CREATE INDEX idx_audit_logs_is_test_data ON audit_logs(is_test_data);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);

COMMENT ON COLUMN audit_logs.account_type IS 'Type of account that performed the action';
COMMENT ON COLUMN audit_logs.is_test_data IS 'Flag indicating if this log entry involves test data';
```

#### Audit Logging Implementation
```python
def log_user_action(user_uuid, session_id, entry_point, action, request, **kwargs):
    """Log user action with UUID and entry point tracking."""
    AuditLog.objects.create(
        user_uuid=user_uuid,
        session_id=session_id,
        entry_point=entry_point,
        action=action,
        resource_type=kwargs.get('resource_type'),
        resource_id=kwargs.get('resource_id'),
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT'),
        request_method=request.method,
        request_path=request.path,
        status_code=kwargs.get('status_code')
    )
```

### Authentication Flow

#### Login Flow
```
1. User accesses portal (e.g., /student or /staff)
2. User submits credentials
3. System validates credentials
4. System retrieves user UUID (or generates if first login)
5. System validates user role against entry point
6. System creates session with unique session_id and entry_point
7. System generates JWT token with UUID, session_id, and entry_point
8. System logs login event with UUID and entry_point
9. System returns JWT token to client
10. Client stores token (httpOnly cookie or localStorage)
```

#### Request Flow
```
1. Client sends request with JWT token
2. Middleware validates token
3. Middleware checks token expiration
4. Middleware validates entry_point matches request path
5. If in renewal window and session active:
   - Generate new token with same entry_point
   - Add to response
6. Extract user_uuid and entry_point from token
7. Load user context
8. Process request
9. Log action with UUID and entry_point
10. Return response (with renewed token if applicable)
```

#### Logout Flow
```
1. Client sends logout request with JWT token
2. System validates token
3. System extracts session_id
4. System blacklists token
5. System destroys session
6. System logs logout event with UUID
7. System returns success response
8. Client clears token
```

### Token Blacklist

#### Blacklist Implementation
```python
def blacklist_token(session_id):
    """Add token to blacklist."""
    redis_client.setex(
        f"blacklist:{session_id}",
        timedelta(hours=1),  # Keep until token would expire
        "revoked"
    )

def is_token_blacklisted(session_id):
    """Check if token is blacklisted."""
    return redis_client.exists(f"blacklist:{session_id}")
```

## API Endpoints

### URL Structure

#### Portal Entry Points

**Student Portal:**
```
https://example.institution.com/student
https://example.institution.com/student/dashboard
https://example.institution.com/student/courses
https://example.institution.com/student/grades
```

**Staff Portal:**
```
https://example.institution.com/staff
https://example.institution.com/staff/dashboard
https://example.institution.com/staff/courses
https://example.institution.com/staff/students
```

**Admin Portal (Optional):**
```
https://example.institution.com/admin
https://example.institution.com/admin/users
https://example.institution.com/admin/settings
```

### Authentication Endpoints

#### POST /api/v1/auth/login/{portal}
**Student Login:**
```
POST /api/v1/auth/login/student

Request:
{
  "email": "student@example.edu",
  "password": "securepassword"
}

Response:
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "uuid": "550e8400-e29b-41d4-a716-446655440000",
    "email": "student@example.edu",
    "roles": ["student"]
  },
  "entry_point": "student",
  "expires_in": 3600
}
```

**Staff Login:**
```
POST /api/v1/auth/login/staff

Request:
{
  "email": "instructor@example.edu",
  "password": "securepassword"
}

Response:
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "uuid": "660e8400-e29b-41d4-a716-446655440001",
    "email": "instructor@example.edu",
    "roles": ["instructor", "staff"]
  },
  "entry_point": "staff",
  "expires_in": 3600
}
```

#### POST /api/v1/auth/logout
```json
Request:
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}

Response:
{
  "message": "Successfully logged out"
}
```

#### POST /api/v1/auth/refresh
```json
Request:
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}

Response:
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 3600
}
```

## Security Considerations

### Token Security
- Use HTTPS only for token transmission
- Store tokens in httpOnly, secure cookies
- Implement CSRF protection
- Use strong signing algorithms (RS256 recommended)
- Rotate signing keys regularly

### Session Security
- Implement session timeout (2 hours recommended)
- Detect and prevent session hijacking
- Monitor for suspicious activity patterns
- Implement concurrent session limits

### UUID Security
- Never expose UUID in URLs
- Use UUID for internal tracking only
- Don't use UUID as sole authentication factor
- Implement rate limiting on UUID-based queries

## Monitoring and Alerting

### Metrics to Monitor
- Token generation rate by entry point
- Token validation failures by entry point
- Token renewal rate
- Session creation/destruction rate by portal
- Average session duration by entry point
- Failed login attempts per UUID and portal
- Cross-portal access attempts

### Alerts
- Unusual number of failed logins for UUID
- Token validation failure spike
- Session hijacking attempts
- Concurrent session violations
- Token blacklist size threshold
- Cross-portal access attempts (potential security breach)
- Entry point validation failures

## Testing Requirements

### Unit Tests
- UUID generation uniqueness
- JWT token generation and validation
- Token expiration handling
- Token renewal logic
- Session management operations

### Integration Tests
- Complete authentication flow
- Token renewal during active session
- Logout and token revocation
- Concurrent session handling
- Audit logging verification

### Security Tests
- Token tampering detection
- Expired token rejection
- Blacklisted token rejection
- Session hijacking prevention
- CSRF protection

## Compliance

### FERPA Compliance
- UUID enables complete audit trail
- All student data access logged with UUID
- Audit logs retained per FERPA requirements
- User consent tracked via UUID

### Data Privacy
- UUID is not personally identifiable
- Audit logs protected with access controls
- Data retention policies enforced
- User data deletion includes UUID references

## References

- [RFC 4122: UUID Specification](https://tools.ietf.org/html/rfc4122)
- [RFC 7519: JWT Specification](https://tools.ietf.org/html/rfc7519)
- [OWASP JWT Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
