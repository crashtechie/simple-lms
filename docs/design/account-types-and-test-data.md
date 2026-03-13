# Account Types and Test Data Management

## Overview

This document defines the requirements and implementation for account type classification (standard, service, test) and test data management within Simple LMS.

## Account Types

### Account Type Classification

Simple LMS supports three distinct account types:

1. **Standard Accounts** - Regular user accounts for students, staff, and instructors
2. **Service Accounts** - Automated accounts for API integrations and system processes
3. **Test Accounts** - Accounts used for testing and development purposes

### Account Type Requirements

#### Standard Accounts

**Purpose**: Regular human users accessing the system

**Characteristics:**
- Associated with real individuals
- Subject to normal authentication requirements
- Full audit logging
- FERPA protections apply
- Normal session timeout (1 hour)
- MFA can be required

**Use Cases:**
- Student accounts
- Instructor accounts
- Staff accounts
- Administrator accounts

#### Service Accounts

**Purpose**: Automated processes and API integrations

**Characteristics:**
- Not associated with individual humans
- Used for system-to-system communication
- API key or certificate-based authentication
- Extended session timeout (configurable)
- Special audit logging for traceability
- Rate limiting applies
- Cannot access UI portals

**Use Cases:**
- Third-party LMS integrations
- Automated grade import/export
- Content delivery system integration
- Reporting and analytics systems
- Backup and maintenance processes

**Security Requirements:**
- Must use API keys or certificates (not passwords)
- API keys must be rotated regularly (90 days)
- Must have specific, limited permissions
- All actions must be logged with service account identifier
- Must have designated owner/responsible party

#### Test Accounts

**Purpose**: Testing and development activities

**Characteristics:**
- Clearly marked as test accounts
- Can be used in non-production environments
- May have relaxed security requirements in test environments
- All data created is marked as test data
- Can be bulk-created and deleted
- Not subject to FERPA protections
- Should not exist in production environment

**Use Cases:**
- Automated testing
- Manual QA testing
- Development and debugging
- Training and demonstrations
- Performance testing

**Restrictions:**
- Must not contain real student data
- Should be visually distinguished in UI
- Must be excluded from production reports
- Should have limited retention period

## Database Schema

### User Account Schema

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    uuid UUID UNIQUE NOT NULL DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255),
    account_type VARCHAR(20) DEFAULT 'standard' CHECK (account_type IN ('standard', 'service', 'test')),
    service_account_owner VARCHAR(255),
    api_key_hash VARCHAR(255),
    api_key_expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    metadata JSONB
);

CREATE INDEX idx_users_uuid ON users(uuid);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_account_type ON users(account_type);
CREATE INDEX idx_users_api_key_hash ON users(api_key_hash) WHERE account_type = 'service';

COMMENT ON COLUMN users.account_type IS 'Account type: standard, service, or test';
COMMENT ON COLUMN users.service_account_owner IS 'Email of person responsible for service account';
COMMENT ON COLUMN users.api_key_hash IS 'Hashed API key for service accounts';
```

### Test Data Marking

All major data tables should include a test data flag:

```sql
-- Example: Courses table
CREATE TABLE courses (
    id SERIAL PRIMARY KEY,
    uuid UUID UNIQUE NOT NULL DEFAULT gen_random_uuid(),
    course_code VARCHAR(50) NOT NULL,
    course_name VARCHAR(255) NOT NULL,
    is_test_data BOOLEAN DEFAULT FALSE,
    created_by_uuid UUID NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_courses_is_test_data ON courses(is_test_data);

-- Example: Enrollments table
CREATE TABLE enrollments (
    id SERIAL PRIMARY KEY,
    uuid UUID UNIQUE NOT NULL DEFAULT gen_random_uuid(),
    student_uuid UUID NOT NULL,
    course_uuid UUID NOT NULL,
    is_test_data BOOLEAN DEFAULT FALSE,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_enrollments_is_test_data ON enrollments(is_test_data);

-- Example: Grades table
CREATE TABLE grades (
    id SERIAL PRIMARY KEY,
    uuid UUID UNIQUE NOT NULL DEFAULT gen_random_uuid(),
    student_uuid UUID NOT NULL,
    assignment_uuid UUID NOT NULL,
    grade DECIMAL(5,2),
    is_test_data BOOLEAN DEFAULT FALSE,
    graded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_grades_is_test_data ON grades(is_test_data);
```

## Implementation

### Account Creation

#### Standard Account Creation

```python
from django.contrib.auth import get_user_model
import uuid

User = get_user_model()

def create_standard_account(email, password, roles):
    """Create a standard user account."""
    user = User.objects.create_user(
        email=email,
        password=password,
        account_type='standard',
        uuid=uuid.uuid4()
    )
    
    for role in roles:
        user.roles.add(role)
    
    log_account_creation(
        user_uuid=str(user.uuid),
        account_type='standard',
        created_by='system'
    )
    
    return user
```

#### Service Account Creation

```python
import secrets
import hashlib
from datetime import datetime, timedelta

def create_service_account(name, owner_email, permissions):
    """Create a service account with API key.
    
    Args:
        name: Service account name/identifier
        owner_email: Email of responsible party
        permissions: List of permission strings
    
    Returns:
        tuple: (user object, api_key)
    """
    # Generate API key
    api_key = f"slms_{secrets.token_urlsafe(32)}"
    api_key_hash = hashlib.sha256(api_key.encode()).hexdigest()
    
    # Create user
    user = User.objects.create(
        email=f"{name}@service.internal",
        account_type='service',
        service_account_owner=owner_email,
        api_key_hash=api_key_hash,
        api_key_expires_at=datetime.utcnow() + timedelta(days=90),
        uuid=uuid.uuid4()
    )
    
    # Assign permissions
    for permission in permissions:
        user.permissions.add(permission)
    
    log_account_creation(
        user_uuid=str(user.uuid),
        account_type='service',
        created_by=owner_email,
        metadata={'name': name}
    )
    
    # Return user and API key (only time it's visible)
    return user, api_key
```

#### Test Account Creation

```python
def create_test_account(email, password, roles, created_by):
    """Create a test account for testing purposes.
    
    Args:
        email: Test account email
        password: Test account password
        roles: List of roles
        created_by: UUID of user creating test account
    """
    # Ensure email indicates test account
    if not email.endswith('@test.internal'):
        raise ValueError('Test account emails must end with @test.internal')
    
    user = User.objects.create_user(
        email=email,
        password=password,
        account_type='test',
        uuid=uuid.uuid4(),
        metadata={'created_by': created_by}
    )
    
    for role in roles:
        user.roles.add(role)
    
    log_account_creation(
        user_uuid=str(user.uuid),
        account_type='test',
        created_by=created_by
    )
    
    return user
```

### Service Account Authentication

```python
def authenticate_service_account(api_key):
    """Authenticate a service account using API key.
    
    Args:
        api_key: API key from request
    
    Returns:
        User object if valid, None otherwise
    """
    if not api_key or not api_key.startswith('slms_'):
        return None
    
    # Hash the provided key
    api_key_hash = hashlib.sha256(api_key.encode()).hexdigest()
    
    try:
        user = User.objects.get(
            account_type='service',
            api_key_hash=api_key_hash,
            is_active=True
        )
        
        # Check if API key is expired
        if user.api_key_expires_at < datetime.utcnow():
            log_security_event(
                user_uuid=str(user.uuid),
                event='expired_api_key',
                details={'expired_at': user.api_key_expires_at.isoformat()}
            )
            return None
        
        # Update last login
        user.last_login = datetime.utcnow()
        user.save(update_fields=['last_login'])
        
        return user
        
    except User.DoesNotExist:
        return None
```

### Test Data Management

#### Automatic Test Data Marking

```python
def create_course(course_data, created_by_user):
    """Create a course with automatic test data marking.
    
    Args:
        course_data: Dictionary of course data
        created_by_user: User creating the course
    
    Returns:
        Course object
    """
    # Automatically mark as test data if created by test account
    is_test_data = created_by_user.account_type == 'test'
    
    course = Course.objects.create(
        course_code=course_data['course_code'],
        course_name=course_data['course_name'],
        is_test_data=is_test_data,
        created_by_uuid=created_by_user.uuid
    )
    
    log_user_action(
        user_uuid=str(created_by_user.uuid),
        action='course_created',
        resource_type='course',
        resource_id=str(course.uuid),
        is_test_data=is_test_data
    )
    
    return course
```

#### Test Data Filtering

```python
def get_courses(user, include_test_data=False):
    """Get courses, optionally filtering out test data.
    
    Args:
        user: User requesting courses
        include_test_data: Whether to include test data
    
    Returns:
        QuerySet of courses
    """
    queryset = Course.objects.all()
    
    # Filter test data unless explicitly requested or user is test account
    if not include_test_data and user.account_type != 'test':
        queryset = queryset.filter(is_test_data=False)
    
    return queryset
```

#### Test Data Cleanup

```python
from django.core.management.base import BaseCommand
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = 'Clean up old test data'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='Delete test data older than this many days'
        )
    
    def handle(self, *args, **options):
        days = options['days']
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Delete old test accounts
        test_accounts = User.objects.filter(
            account_type='test',
            created_at__lt=cutoff_date
        )
        account_count = test_accounts.count()
        test_accounts.delete()
        
        # Delete old test data
        test_courses = Course.objects.filter(
            is_test_data=True,
            created_at__lt=cutoff_date
        )
        course_count = test_courses.count()
        test_courses.delete()
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Deleted {account_count} test accounts and {course_count} test courses'
            )
        )
```

## UI Indicators

### Test Account Badge

```jsx
const UserBadge = ({ user }) => {
  if (user.account_type === 'test') {
    return (
      <span className="badge badge-warning" role="status">
        <span className="sr-only">Account Type: </span>
        TEST ACCOUNT
      </span>
    );
  }
  
  if (user.account_type === 'service') {
    return (
      <span className="badge badge-info" role="status">
        <span className="sr-only">Account Type: </span>
        SERVICE ACCOUNT
      </span>
    );
  }
  
  return null;
};
```

### Test Data Indicator

```jsx
const TestDataBanner = ({ isTestData }) => {
  if (!isTestData) return null;
  
  return (
    <div 
      className="alert alert-warning test-data-banner" 
      role="alert"
      aria-live="polite"
    >
      <strong>Test Data:</strong> This record is marked as test data and will not appear in production reports.
    </div>
  );
};
```

## API Endpoints

### Account Management

```python
# Create service account (admin only)
POST /api/v1/admin/accounts/service
{
  "name": "grade-import-service",
  "owner_email": "admin@example.edu",
  "permissions": ["read:courses", "write:grades"]
}

Response:
{
  "user_uuid": "...",
  "api_key": "slms_...",
  "expires_at": "2026-06-12T00:00:00Z",
  "message": "Save this API key securely. It will not be shown again."
}

# Create test account (admin only)
POST /api/v1/admin/accounts/test
{
  "email": "test.student@test.internal",
  "password": "testpass123",
  "roles": ["student"]
}

# List accounts by type
GET /api/v1/admin/accounts?account_type=service
GET /api/v1/admin/accounts?account_type=test

# Rotate service account API key
POST /api/v1/admin/accounts/{uuid}/rotate-key
```

## Monitoring and Reporting

### Metrics to Track

- Number of active service accounts
- Number of test accounts
- API key expiration dates
- Service account API usage
- Test data volume
- Test account age

### Reports

#### Service Account Audit Report

```sql
SELECT 
    u.uuid,
    u.email,
    u.service_account_owner,
    u.api_key_expires_at,
    u.last_login,
    COUNT(al.id) as action_count
FROM users u
LEFT JOIN audit_logs al ON al.user_uuid = u.uuid
WHERE u.account_type = 'service'
GROUP BY u.uuid
ORDER BY u.api_key_expires_at ASC;
```

#### Test Data Summary Report

```sql
SELECT 
    'courses' as table_name,
    COUNT(*) as test_record_count
FROM courses
WHERE is_test_data = TRUE

UNION ALL

SELECT 
    'enrollments' as table_name,
    COUNT(*) as test_record_count
FROM enrollments
WHERE is_test_data = TRUE

UNION ALL

SELECT 
    'grades' as table_name,
    COUNT(*) as test_record_count
FROM grades
WHERE is_test_data = TRUE;
```

## Security Considerations

### Service Accounts

- API keys must be stored securely (encrypted at rest)
- API keys must be transmitted only over HTTPS
- Failed authentication attempts must be rate-limited
- Service accounts must have minimal required permissions
- Service account activity must be monitored for anomalies
- API keys must be rotated every 90 days
- Expired API keys must be automatically disabled

### Test Accounts

- Test accounts must not exist in production
- Test accounts must be clearly labeled in all interfaces
- Test accounts should have automatic expiration
- Test data must be excluded from production reports
- Test data must not contain real PII
- Test accounts must not have access to production data

## Compliance

### FERPA Considerations

- Test accounts are NOT subject to FERPA protections
- Test data must not contain real student information
- Service accounts accessing student data must be logged
- Service account owners are responsible for compliance

### Audit Requirements

- All service account actions must be logged
- Service account API key creation and rotation must be logged
- Test account creation and deletion must be logged
- Test data creation must be flagged in audit logs

## Migration Strategy

### Adding Account Types to Existing System

```sql
-- Add account_type column with default
ALTER TABLE users 
ADD COLUMN account_type VARCHAR(20) DEFAULT 'standard' 
CHECK (account_type IN ('standard', 'service', 'test'));

-- Add service account columns
ALTER TABLE users ADD COLUMN service_account_owner VARCHAR(255);
ALTER TABLE users ADD COLUMN api_key_hash VARCHAR(255);
ALTER TABLE users ADD COLUMN api_key_expires_at TIMESTAMP;

-- Create indexes
CREATE INDEX idx_users_account_type ON users(account_type);

-- Update existing users to standard
UPDATE users SET account_type = 'standard' WHERE account_type IS NULL;
```

### Adding Test Data Flags

```sql
-- Add is_test_data to all major tables
ALTER TABLE courses ADD COLUMN is_test_data BOOLEAN DEFAULT FALSE;
ALTER TABLE enrollments ADD COLUMN is_test_data BOOLEAN DEFAULT FALSE;
ALTER TABLE grades ADD COLUMN is_test_data BOOLEAN DEFAULT FALSE;

-- Create indexes
CREATE INDEX idx_courses_is_test_data ON courses(is_test_data);
CREATE INDEX idx_enrollments_is_test_data ON enrollments(is_test_data);
CREATE INDEX idx_grades_is_test_data ON grades(is_test_data);
```

## References

- [OWASP API Security](https://owasp.org/www-project-api-security/)
- [Service Account Best Practices](https://cloud.google.com/iam/docs/service-accounts)
- [Test Data Management](https://www.softwaretestinghelp.com/test-data-management/)
