# Support Account and Impersonation Design

## Overview

Customer support personnel need the ability to troubleshoot and validate student/staff issues by viewing the system from the user's perspective. This document defines the requirements and implementation for support accounts with secure impersonation capabilities.

## Account Type: Support Account

### Purpose

Support accounts are specialized standard accounts with additional permissions to:
- View user sessions and activity
- Impersonate users to reproduce and troubleshoot issues
- Access support-specific tools and dashboards
- Create temporary test accounts for validation

### Characteristics

- **Account Type**: `standard` (with `support` role)
- **Authentication**: Standard password + mandatory MFA
- **Session Timeout**: 1 hour (same as standard accounts)
- **Audit Logging**: Enhanced logging of all support actions
- **FERPA Compliance**: Full audit trail required
- **Access Level**: Read-only by default, write with explicit justification

## Support Roles

### Role Hierarchy

```python
SUPPORT_ROLES = {
    'support_tier1': {
        'description': 'Basic support - can view user data, cannot impersonate',
        'permissions': [
            'view:user_profile',
            'view:user_courses',
            'view:user_grades',
            'view:support_tickets',
            'create:test_accounts',
        ]
    },
    'support_tier2': {
        'description': 'Advanced support - can impersonate with approval',
        'permissions': [
            'view:user_profile',
            'view:user_courses',
            'view:user_grades',
            'view:support_tickets',
            'create:test_accounts',
            'impersonate:user',  # Requires justification
            'view:audit_logs',
        ]
    },
    'support_manager': {
        'description': 'Support management - full access with oversight',
        'permissions': [
            'view:user_profile',
            'view:user_courses',
            'view:user_grades',
            'view:support_tickets',
            'create:test_accounts',
            'impersonate:user',
            'view:audit_logs',
            'approve:impersonation',
            'manage:support_accounts',
        ]
    }
}
```

## Impersonation Requirements

### Security Requirements

1. **Mandatory MFA**: Support staff must have MFA enabled
2. **Justification Required**: Every impersonation must include a reason (ticket number)
3. **Time-Limited**: Impersonation sessions expire after 30 minutes
4. **Read-Only Default**: Impersonation is read-only unless explicitly elevated
5. **Audit Trail**: Complete logging of all actions during impersonation
6. **User Notification**: Users are notified when their account is accessed
7. **Approval Workflow**: Tier 2 impersonation requires manager approval for sensitive accounts

### FERPA Compliance

- All impersonation events logged with support staff identity
- Justification (ticket number) required and logged
- User notification sent after impersonation session ends
- Monthly audit reports of all impersonation activity
- Impersonation limited to legitimate support purposes only

## Database Schema

### Impersonation Sessions Table

```sql
CREATE TABLE impersonation_sessions (
    id SERIAL PRIMARY KEY,
    session_uuid UUID UNIQUE NOT NULL DEFAULT gen_random_uuid(),
    support_user_uuid UUID NOT NULL REFERENCES users(uuid),
    target_user_uuid UUID NOT NULL REFERENCES users(uuid),
    justification TEXT NOT NULL,
    ticket_number VARCHAR(50),
    approved_by_uuid UUID REFERENCES users(uuid),
    started_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP,
    expires_at TIMESTAMP NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    access_level VARCHAR(20) DEFAULT 'read_only' CHECK (access_level IN ('read_only', 'read_write')),
    ip_address INET,
    user_agent TEXT,
    actions_taken JSONB DEFAULT '[]'::jsonb,
    
    CONSTRAINT valid_session_duration CHECK (expires_at > started_at),
    CONSTRAINT valid_end_time CHECK (ended_at IS NULL OR ended_at >= started_at)
);

CREATE INDEX idx_impersonation_support_user ON impersonation_sessions(support_user_uuid);
CREATE INDEX idx_impersonation_target_user ON impersonation_sessions(target_user_uuid);
CREATE INDEX idx_impersonation_active ON impersonation_sessions(is_active) WHERE is_active = TRUE;
CREATE INDEX idx_impersonation_started_at ON impersonation_sessions(started_at);

COMMENT ON TABLE impersonation_sessions IS 'Tracks support staff impersonation sessions for audit and compliance';
```

### Support Actions Log

```sql
CREATE TABLE support_actions_log (
    id SERIAL PRIMARY KEY,
    action_uuid UUID UNIQUE NOT NULL DEFAULT gen_random_uuid(),
    support_user_uuid UUID NOT NULL REFERENCES users(uuid),
    impersonation_session_uuid UUID REFERENCES impersonation_sessions(session_uuid),
    action_type VARCHAR(50) NOT NULL,
    target_user_uuid UUID REFERENCES users(uuid),
    resource_type VARCHAR(50),
    resource_id VARCHAR(100),
    action_details JSONB,
    justification TEXT,
    performed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ip_address INET,
    user_agent TEXT
);

CREATE INDEX idx_support_actions_support_user ON support_actions_log(support_user_uuid);
CREATE INDEX idx_support_actions_target_user ON support_actions_log(target_user_uuid);
CREATE INDEX idx_support_actions_session ON support_actions_log(impersonation_session_uuid);
CREATE INDEX idx_support_actions_performed_at ON support_actions_log(performed_at);
CREATE INDEX idx_support_actions_type ON support_actions_log(action_type);
```

## Implementation

### Starting Impersonation Session

```python
# core/impersonation.py
from django.core.exceptions import PermissionDenied
from datetime import datetime, timedelta
import uuid

class ImpersonationManager:
    """Manage user impersonation for support staff."""
    
    def start_impersonation(
        self,
        support_user,
        target_user_email,
        justification,
        ticket_number=None,
        access_level='read_only',
        request=None
    ):
        """Start an impersonation session.
        
        Args:
            support_user: Support staff user object
            target_user_email: Email of user to impersonate
            justification: Reason for impersonation
            ticket_number: Support ticket number
            access_level: 'read_only' or 'read_write'
            request: HTTP request object
        
        Returns:
            ImpersonationSession object
        
        Raises:
            PermissionDenied: If support user lacks permission
        """
        # Verify support user has permission
        if not support_user.has_perm('impersonate:user'):
            raise PermissionDenied('User does not have impersonation permission')
        
        # Verify MFA is enabled
        if not support_user.mfa_enabled:
            raise PermissionDenied('MFA must be enabled for impersonation')
        
        # Get target user
        try:
            target_user = User.objects.get(email=target_user_email)
        except User.DoesNotExist:
            raise ValueError(f'User not found: {target_user_email}')
        
        # Cannot impersonate service accounts
        if target_user.account_type == 'service':
            raise PermissionDenied('Cannot impersonate service accounts')
        
        # Check if approval required (for admin/staff accounts)
        requires_approval = self._requires_approval(support_user, target_user)
        
        if requires_approval and access_level == 'read_write':
            raise PermissionDenied(
                'Manager approval required for write access to this account'
            )
        
        # Validate justification
        if not justification or len(justification) < 10:
            raise ValueError('Justification must be at least 10 characters')
        
        # Create impersonation session
        session = ImpersonationSession.objects.create(
            session_uuid=uuid.uuid4(),
            support_user_uuid=support_user.uuid,
            target_user_uuid=target_user.uuid,
            justification=justification,
            ticket_number=ticket_number,
            access_level=access_level,
            expires_at=datetime.utcnow() + timedelta(minutes=30),
            ip_address=self._get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT') if request else None
        )
        
        # Log the action
        self._log_support_action(
            support_user=support_user,
            action_type='impersonation_started',
            target_user=target_user,
            session=session,
            justification=justification,
            request=request
        )
        
        # Send notification to target user (async)
        from core.tasks import send_impersonation_notification
        send_impersonation_notification.delay(
            target_user_uuid=str(target_user.uuid),
            support_user_name=support_user.get_full_name(),
            started_at=session.started_at.isoformat()
        )
        
        return session
    
    def end_impersonation(self, session_uuid, support_user):
        """End an impersonation session.
        
        Args:
            session_uuid: UUID of impersonation session
            support_user: Support staff user object
        """
        try:
            session = ImpersonationSession.objects.get(
                session_uuid=session_uuid,
                support_user_uuid=support_user.uuid,
                is_active=True
            )
        except ImpersonationSession.DoesNotExist:
            raise ValueError('Active impersonation session not found')
        
        # End the session
        session.ended_at = datetime.utcnow()
        session.is_active = False
        session.save()
        
        # Log the action
        self._log_support_action(
            support_user=support_user,
            action_type='impersonation_ended',
            target_user=User.objects.get(uuid=session.target_user_uuid),
            session=session,
            justification='Session ended'
        )
        
        # Send summary notification
        from core.tasks import send_impersonation_summary
        send_impersonation_summary.delay(
            session_uuid=str(session_uuid)
        )
    
    def _requires_approval(self, support_user, target_user):
        """Check if impersonation requires manager approval."""
        # Tier 1 support cannot impersonate at all
        if support_user.has_role('support_tier1'):
            return True
        
        # Impersonating admin/staff requires approval
        if target_user.has_any_role(['admin', 'staff', 'instructor']):
            return True
        
        return False
    
    @staticmethod
    def _get_client_ip(request):
        """Extract client IP from request."""
        if not request:
            return None
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR')
    
    def _log_support_action(
        self,
        support_user,
        action_type,
        target_user,
        session=None,
        justification=None,
        request=None
    ):
        """Log support action to audit trail."""
        SupportActionLog.objects.create(
            action_uuid=uuid.uuid4(),
            support_user_uuid=support_user.uuid,
            impersonation_session_uuid=session.session_uuid if session else None,
            action_type=action_type,
            target_user_uuid=target_user.uuid,
            justification=justification,
            ip_address=self._get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT') if request else None
        )
```

### Impersonation Middleware

```python
# core/middleware.py
class ImpersonationMiddleware:
    """Middleware to handle impersonation sessions."""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Check for active impersonation session
        impersonation_token = request.COOKIES.get('impersonation_token')
        
        if impersonation_token:
            session = self._get_active_session(impersonation_token)
            
            if session:
                # Set impersonation context
                request.is_impersonating = True
                request.impersonation_session = session
                request.support_user = User.objects.get(uuid=session.support_user_uuid)
                request.user = User.objects.get(uuid=session.target_user_uuid)
                request.impersonation_access_level = session.access_level
                
                # Track action
                self._track_action(request, session)
            else:
                # Invalid or expired session
                request.is_impersonating = False
        else:
            request.is_impersonating = False
        
        response = self.get_response(request)
        
        # Add impersonation banner header
        if getattr(request, 'is_impersonating', False):
            response['X-Impersonation-Active'] = 'true'
            response['X-Impersonation-Access-Level'] = request.impersonation_access_level
        
        return response
    
    def _get_active_session(self, token):
        """Get active impersonation session from token."""
        try:
            session = ImpersonationSession.objects.get(
                session_uuid=token,
                is_active=True,
                expires_at__gt=datetime.utcnow()
            )
            return session
        except ImpersonationSession.DoesNotExist:
            return None
    
    def _track_action(self, request, session):
        """Track action during impersonation."""
        # Only track significant actions (not every GET request)
        if request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            action_data = {
                'method': request.method,
                'path': request.path,
                'timestamp': datetime.utcnow().isoformat()
            }
            
            # Append to session actions
            session.actions_taken.append(action_data)
            session.save(update_fields=['actions_taken'])
```

### Write Protection Decorator

```python
# core/decorators.py
from functools import wraps
from django.http import JsonResponse

def impersonation_write_protected(view_func):
    """Decorator to prevent write operations during read-only impersonation."""
    
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if getattr(request, 'is_impersonating', False):
            access_level = getattr(request, 'impersonation_access_level', 'read_only')
            
            if access_level == 'read_only' and request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
                return JsonResponse({
                    'error': 'Write operations not allowed during read-only impersonation',
                    'impersonation_session': str(request.impersonation_session.session_uuid)
                }, status=403)
        
        return view_func(request, *args, **kwargs)
    
    return wrapper

# Usage
@impersonation_write_protected
def submit_assignment(request, assignment_id):
    # This will be blocked during read-only impersonation
    pass
```



## API Endpoints

### Start Impersonation

```http
POST /api/v1/support/impersonate
Authorization: Bearer {support_user_jwt}
Content-Type: application/json

{
  "target_user_email": "student@example.edu",
  "justification": "Investigating grade display issue reported in ticket #12345",
  "ticket_number": "TICKET-12345",
  "access_level": "read_only"
}

Response 200:
{
  "session_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "impersonation_token": "imp_abc123...",
  "target_user": {
    "uuid": "...",
    "email": "student@example.edu",
    "name": "John Doe"
  },
  "expires_at": "2026-03-12T11:30:00Z",
  "access_level": "read_only",
  "message": "Impersonation session started. User will be notified."
}

Response 403:
{
  "error": "Manager approval required for this account",
  "requires_approval": true
}
```

### End Impersonation

```http
POST /api/v1/support/impersonate/end
Authorization: Bearer {support_user_jwt}
Content-Type: application/json

{
  "session_uuid": "550e8400-e29b-41d4-a716-446655440000"
}

Response 200:
{
  "message": "Impersonation session ended",
  "duration_minutes": 15,
  "actions_count": 8
}
```

### Get Active Impersonation Sessions

```http
GET /api/v1/support/impersonate/active
Authorization: Bearer {support_user_jwt}

Response 200:
{
  "sessions": [
    {
      "session_uuid": "...",
      "target_user_email": "student@example.edu",
      "started_at": "2026-03-12T10:00:00Z",
      "expires_at": "2026-03-12T10:30:00Z",
      "access_level": "read_only",
      "ticket_number": "TICKET-12345"
    }
  ]
}
```

### Request Approval for Impersonation

```http
POST /api/v1/support/impersonate/request-approval
Authorization: Bearer {support_user_jwt}
Content-Type: application/json

{
  "target_user_email": "instructor@example.edu",
  "justification": "Need to verify grade submission workflow issue",
  "ticket_number": "TICKET-12346",
  "access_level": "read_write"
}

Response 200:
{
  "approval_request_id": "...",
  "status": "pending",
  "message": "Approval request sent to support manager"
}
```

### Approve Impersonation Request (Manager Only)

```http
POST /api/v1/support/impersonate/approve/{approval_request_id}
Authorization: Bearer {manager_jwt}
Content-Type: application/json

{
  "approved": true,
  "notes": "Approved for grade submission investigation"
}

Response 200:
{
  "message": "Impersonation request approved",
  "session_uuid": "...",
  "impersonation_token": "imp_xyz789..."
}
```

## Frontend Implementation

### Impersonation Banner

```jsx
// components/ImpersonationBanner.jsx
import React from 'react';
import { useImpersonation } from '../hooks/useImpersonation';

const ImpersonationBanner = () => {
  const { isImpersonating, session, endImpersonation } = useImpersonation();
  
  if (!isImpersonating) return null;
  
  const timeRemaining = Math.floor(
    (new Date(session.expires_at) - new Date()) / 1000 / 60
  );
  
  return (
    <div 
      className="impersonation-banner"
      role="alert"
      aria-live="polite"
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        backgroundColor: '#ff6b6b',
        color: 'white',
        padding: '12px',
        zIndex: 9999,
        textAlign: 'center',
        fontWeight: 'bold'
      }}
    >
      <span className="sr-only">Warning: </span>
      SUPPORT MODE: Viewing as {session.target_user.email} 
      ({session.access_level.toUpperCase()})
      {' | '}
      Time remaining: {timeRemaining} minutes
      {' | '}
      Ticket: {session.ticket_number}
      {' | '}
      <button 
        onClick={endImpersonation}
        style={{
          marginLeft: '20px',
          padding: '4px 12px',
          backgroundColor: 'white',
          color: '#ff6b6b',
          border: 'none',
          borderRadius: '4px',
          cursor: 'pointer',
          fontWeight: 'bold'
        }}
        aria-label="End impersonation session"
      >
        End Session
      </button>
    </div>
  );
};

export default ImpersonationBanner;
```

### Impersonation Start Dialog

```jsx
// components/ImpersonationDialog.jsx
import React, { useState } from 'react';

const ImpersonationDialog = ({ onStart, onCancel }) => {
  const [email, setEmail] = useState('');
  const [justification, setJustification] = useState('');
  const [ticketNumber, setTicketNumber] = useState('');
  const [accessLevel, setAccessLevel] = useState('read_only');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    
    try {
      await onStart({
        target_user_email: email,
        justification,
        ticket_number: ticketNumber,
        access_level: accessLevel
      });
    } catch (err) {
      setError(err.message || 'Failed to start impersonation');
      setLoading(false);
    }
  };
  
  return (
    <div className="modal" role="dialog" aria-labelledby="impersonation-title">
      <div className="modal-content">
        <h2 id="impersonation-title">Start Impersonation Session</h2>
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="user-email">User Email</label>
            <input
              type="email"
              id="user-email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              aria-required="true"
              placeholder="student@example.edu"
            />
          </div>
          
          <div className="form-group">
            <label htmlFor="ticket-number">Ticket Number</label>
            <input
              type="text"
              id="ticket-number"
              value={ticketNumber}
              onChange={(e) => setTicketNumber(e.target.value)}
              required
              aria-required="true"
              placeholder="TICKET-12345"
            />
          </div>
          
          <div className="form-group">
            <label htmlFor="justification">Justification</label>
            <textarea
              id="justification"
              value={justification}
              onChange={(e) => setJustification(e.target.value)}
              required
              aria-required="true"
              minLength={10}
              rows={3}
              placeholder="Describe the issue you're investigating..."
            />
            <small>Minimum 10 characters</small>
          </div>
          
          <div className="form-group">
            <label htmlFor="access-level">Access Level</label>
            <select
              id="access-level"
              value={accessLevel}
              onChange={(e) => setAccessLevel(e.target.value)}
              aria-required="true"
            >
              <option value="read_only">Read Only (Recommended)</option>
              <option value="read_write">Read/Write (Requires approval for some accounts)</option>
            </select>
          </div>
          
          {error && (
            <div className="error-message" role="alert">
              {error}
            </div>
          )}
          
          <div className="form-actions">
            <button 
              type="button" 
              onClick={onCancel}
              disabled={loading}
            >
              Cancel
            </button>
            <button 
              type="submit" 
              disabled={loading}
              className="btn-primary"
            >
              {loading ? 'Starting...' : 'Start Impersonation'}
            </button>
          </div>
        </form>
        
        <div className="warning-notice" role="note">
          <strong>Important:</strong>
          <ul>
            <li>All actions will be logged and audited</li>
            <li>User will be notified of this access</li>
            <li>Session expires after 30 minutes</li>
            <li>Use only for legitimate support purposes</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default ImpersonationDialog;
```

## User Notifications

### Impersonation Started Email

```html
Subject: Support Access Notification

Dear [User Name],

This is to notify you that a member of our support team accessed your account 
to assist with a technical issue.

Details:
- Support Staff: [Support Staff Name]
- Access Time: [Timestamp]
- Access Level: [Read Only / Read-Write]
- Ticket Number: [Ticket Number]
- Reason: [Justification]

This access was logged for security and compliance purposes. If you did not 
request support assistance, please contact us immediately at support@example.edu.

Your privacy and security are important to us. All support access is monitored 
and audited in accordance with FERPA regulations.

Thank you,
Simple LMS Support Team
```

### Impersonation Summary Email

```html
Subject: Support Access Summary

Dear [User Name],

A support session on your account has ended. Here's a summary:

Session Details:
- Support Staff: [Support Staff Name]
- Started: [Start Time]
- Ended: [End Time]
- Duration: [Duration in minutes]
- Access Level: [Read Only / Read-Write]
- Ticket Number: [Ticket Number]

Actions Performed:
- Viewed [X] pages
- [List of significant actions if any]

If you have any questions about this access, please reference ticket 
[Ticket Number] when contacting support.

Thank you,
Simple LMS Support Team
```

## Support Dashboard

### Active Sessions View

```jsx
// pages/SupportDashboard.jsx
const SupportDashboard = () => {
  const [activeSessions, setActiveSessions] = useState([]);
  
  return (
    <div className="support-dashboard">
      <h1>Support Dashboard</h1>
      
      <section aria-labelledby="active-sessions-heading">
        <h2 id="active-sessions-heading">Active Impersonation Sessions</h2>
        
        {activeSessions.length === 0 ? (
          <p>No active impersonation sessions</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Support Staff</th>
                <th>Target User</th>
                <th>Started</th>
                <th>Expires</th>
                <th>Access Level</th>
                <th>Ticket</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {activeSessions.map(session => (
                <tr key={session.session_uuid}>
                  <td>{session.support_user.name}</td>
                  <td>{session.target_user.email}</td>
                  <td>{formatTime(session.started_at)}</td>
                  <td>{formatTime(session.expires_at)}</td>
                  <td>
                    <span className={`badge badge-${session.access_level}`}>
                      {session.access_level}
                    </span>
                  </td>
                  <td>{session.ticket_number}</td>
                  <td>
                    <button onClick={() => viewSession(session.session_uuid)}>
                      View Details
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  );
};
```

## Audit and Compliance

### Monthly Impersonation Report

```sql
-- Monthly impersonation activity report
SELECT 
    DATE_TRUNC('day', started_at) as date,
    COUNT(*) as total_sessions,
    COUNT(DISTINCT support_user_uuid) as unique_support_staff,
    COUNT(DISTINCT target_user_uuid) as unique_users_accessed,
    AVG(EXTRACT(EPOCH FROM (ended_at - started_at))/60) as avg_duration_minutes,
    SUM(CASE WHEN access_level = 'read_write' THEN 1 ELSE 0 END) as write_access_sessions
FROM impersonation_sessions
WHERE started_at >= DATE_TRUNC('month', CURRENT_DATE)
    AND started_at < DATE_TRUNC('month', CURRENT_DATE) + INTERVAL '1 month'
GROUP BY DATE_TRUNC('day', started_at)
ORDER BY date;
```

### Support Staff Activity Report

```sql
-- Individual support staff impersonation activity
SELECT 
    u.email as support_staff_email,
    u.first_name || ' ' || u.last_name as support_staff_name,
    COUNT(is2.id) as total_sessions,
    AVG(EXTRACT(EPOCH FROM (is2.ended_at - is2.started_at))/60) as avg_duration_minutes,
    MAX(is2.started_at) as last_impersonation,
    COUNT(DISTINCT is2.target_user_uuid) as unique_users_accessed
FROM users u
JOIN impersonation_sessions is2 ON u.uuid = is2.support_user_uuid
WHERE is2.started_at >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY u.uuid, u.email, u.first_name, u.last_name
ORDER BY total_sessions DESC;
```

### Anomaly Detection

```python
# core/monitoring.py
def detect_impersonation_anomalies():
    """Detect unusual impersonation patterns."""
    alerts = []
    
    # Check for excessive impersonation by single support staff
    excessive_sessions = ImpersonationSession.objects.filter(
        started_at__gte=datetime.utcnow() - timedelta(days=1)
    ).values('support_user_uuid').annotate(
        session_count=Count('id')
    ).filter(session_count__gt=20)
    
    for record in excessive_sessions:
        alerts.append({
            'type': 'excessive_impersonation',
            'support_user_uuid': record['support_user_uuid'],
            'session_count': record['session_count'],
            'severity': 'high'
        })
    
    # Check for impersonation without ticket numbers
    missing_tickets = ImpersonationSession.objects.filter(
        started_at__gte=datetime.utcnow() - timedelta(days=7),
        ticket_number__isnull=True
    ).count()
    
    if missing_tickets > 0:
        alerts.append({
            'type': 'missing_ticket_numbers',
            'count': missing_tickets,
            'severity': 'medium'
        })
    
    # Check for long-duration sessions
    long_sessions = ImpersonationSession.objects.filter(
        is_active=True,
        started_at__lt=datetime.utcnow() - timedelta(minutes=25)
    )
    
    for session in long_sessions:
        alerts.append({
            'type': 'long_duration_session',
            'session_uuid': str(session.session_uuid),
            'duration_minutes': (datetime.utcnow() - session.started_at).seconds / 60,
            'severity': 'low'
        })
    
    return alerts
```

## Testing Support Accounts

### Creating Test Support Accounts

```python
# management/commands/create_support_accounts.py
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = 'Create support test accounts'
    
    def handle(self, *args, **options):
        # Create Tier 1 support
        tier1 = User.objects.create_user(
            email='support.tier1@test.internal',
            password='testpass123',
            account_type='test',
            first_name='Tier1',
            last_name='Support'
        )
        tier1.roles.add(Role.objects.get(name='support_tier1'))
        
        # Create Tier 2 support
        tier2 = User.objects.create_user(
            email='support.tier2@test.internal',
            password='testpass123',
            account_type='test',
            first_name='Tier2',
            last_name='Support'
        )
        tier2.roles.add(Role.objects.get(name='support_tier2'))
        
        # Create Support Manager
        manager = User.objects.create_user(
            email='support.manager@test.internal',
            password='testpass123',
            account_type='test',
            first_name='Manager',
            last_name='Support'
        )
        manager.roles.add(Role.objects.get(name='support_manager'))
        
        self.stdout.write(self.style.SUCCESS('Support test accounts created'))
```

## Security Considerations

1. **MFA Enforcement**: All support accounts must have MFA enabled
2. **Session Timeout**: Impersonation sessions automatically expire after 30 minutes
3. **Audit Trail**: Complete logging of all impersonation activities
4. **User Notification**: Users are always notified of support access
5. **Justification Required**: Every impersonation must have a documented reason
6. **Access Levels**: Default to read-only, require approval for write access
7. **IP Tracking**: All impersonation sessions track IP address and user agent
8. **Anomaly Detection**: Automated monitoring for unusual patterns
9. **Regular Audits**: Monthly review of all impersonation activity
10. **Training Required**: Support staff must complete training before access

## Conclusion

Support accounts with impersonation capabilities provide essential troubleshooting tools while maintaining security, compliance, and user privacy. The design ensures:

- Complete audit trail for FERPA compliance
- User notification and transparency
- Time-limited, purpose-specific access
- Read-only default with approval workflow for write access
- Anomaly detection and monitoring
- Clear separation between support tiers

## References

- [FERPA Guidance on Technical Support Access](https://studentprivacy.ed.gov/)
- [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [Zendesk Support Account Best Practices](https://support.zendesk.com/)
- [Salesforce User Impersonation](https://help.salesforce.com/)
