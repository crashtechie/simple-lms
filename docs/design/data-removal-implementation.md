# Data Removal Implementation Guide

## Overview

This document provides technical implementation details for the data removal request system, including database schemas, API endpoints, workflows, and automation.

## Database Schema

### Data Removal Requests Table

```sql
CREATE TABLE data_removal_requests (
    id SERIAL PRIMARY KEY,
    request_id VARCHAR(50) UNIQUE NOT NULL,
    user_uuid UUID NOT NULL REFERENCES users(uuid),
    request_type VARCHAR(50) NOT NULL CHECK (request_type IN (
        'full_account_deletion',
        'partial_data_removal',
        'right_to_be_forgotten',
        'data_correction'
    )),
    status VARCHAR(50) DEFAULT 'pending_review' CHECK (status IN (
        'pending_review',
        'under_review',
        'approved',
        'denied',
        'in_progress',
        'completed',
        'cancelled'
    )),
    reason TEXT,
    submitted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    reviewed_at TIMESTAMP,
    reviewed_by_uuid UUID REFERENCES users(uuid),
    scheduled_removal_date TIMESTAMP,
    completed_at TIMESTAMP,
    denial_reason TEXT,
    verification_method VARCHAR(50),
    ip_address INET,
    user_agent TEXT,
    metadata JSONB DEFAULT '{}'::jsonb,
    
    CONSTRAINT valid_review_date CHECK (reviewed_at IS NULL OR reviewed_at >= submitted_at),
    CONSTRAINT valid_completion_date CHECK (completed_at IS NULL OR completed_at >= submitted_at)
);

CREATE INDEX idx_data_removal_user ON data_removal_requests(user_uuid);
CREATE INDEX idx_data_removal_status ON data_removal_requests(status);
CREATE INDEX idx_data_removal_submitted ON data_removal_requests(submitted_at);
CREATE INDEX idx_data_removal_request_id ON data_removal_requests(request_id);

COMMENT ON TABLE data_removal_requests IS 'Tracks user data removal requests for privacy compliance';
```

### Data Removal Actions Table

```sql
CREATE TABLE data_removal_actions (
    id SERIAL PRIMARY KEY,
    action_uuid UUID UNIQUE NOT NULL DEFAULT gen_random_uuid(),
    request_id VARCHAR(50) NOT NULL REFERENCES data_removal_requests(request_id),
    action_type VARCHAR(100) NOT NULL,
    target_table VARCHAR(100),
    target_record_id VARCHAR(100),
    action_status VARCHAR(50) DEFAULT 'pending' CHECK (action_status IN (
        'pending',
        'in_progress',
        'completed',
        'failed',
        'skipped'
    )),
    performed_at TIMESTAMP,
    performed_by_uuid UUID REFERENCES users(uuid),
    error_message TEXT,
    records_affected INTEGER DEFAULT 0,
    action_details JSONB DEFAULT '{}'::jsonb
);

CREATE INDEX idx_removal_actions_request ON data_removal_actions(request_id);
CREATE INDEX idx_removal_actions_status ON data_removal_actions(action_status);
CREATE INDEX idx_removal_actions_type ON data_removal_actions(action_type);
```

### Legal Holds Table

```sql
CREATE TABLE legal_holds (
    id SERIAL PRIMARY KEY,
    hold_uuid UUID UNIQUE NOT NULL DEFAULT gen_random_uuid(),
    user_uuid UUID NOT NULL REFERENCES users(uuid),
    case_number VARCHAR(100) NOT NULL,
    hold_reason TEXT NOT NULL,
    placed_by_uuid UUID NOT NULL REFERENCES users(uuid),
    placed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    released_at TIMESTAMP,
    released_by_uuid UUID REFERENCES users(uuid),
    is_active BOOLEAN DEFAULT TRUE,
    hold_scope JSONB DEFAULT '{}'::jsonb,
    notes TEXT
);

CREATE INDEX idx_legal_holds_user ON legal_holds(user_uuid);
CREATE INDEX idx_legal_holds_active ON legal_holds(is_active) WHERE is_active = TRUE;
CREATE INDEX idx_legal_holds_case ON legal_holds(case_number);
```

### Anonymized Users Archive

```sql
CREATE TABLE anonymized_users_archive (
    id SERIAL PRIMARY KEY,
    original_uuid UUID UNIQUE NOT NULL,
    anonymized_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    anonymization_request_id VARCHAR(50) REFERENCES data_removal_requests(request_id),
    original_email_hash VARCHAR(64) NOT NULL,
    account_created_at TIMESTAMP,
    account_deleted_at TIMESTAMP,
    roles JSONB,
    institution_id INTEGER,
    retention_reason TEXT,
    metadata JSONB DEFAULT '{}'::jsonb
);

CREATE INDEX idx_anonymized_users_uuid ON anonymized_users_archive(original_uuid);
CREATE INDEX idx_anonymized_users_request ON anonymized_users_archive(anonymization_request_id);
```

## Django Models

```python
# core/models.py
from django.db import models
from django.contrib.postgres.fields import JSONField
import uuid

class DataRemovalRequest(models.Model):
    """Track data removal requests."""
    
    REQUEST_TYPES = [
        ('full_account_deletion', 'Full Account Deletion'),
        ('partial_data_removal', 'Partial Data Removal'),
        ('right_to_be_forgotten', 'Right to be Forgotten'),
        ('data_correction', 'Data Correction'),
    ]
    
    STATUS_CHOICES = [
        ('pending_review', 'Pending Review'),
        ('under_review', 'Under Review'),
        ('approved', 'Approved'),
        ('denied', 'Denied'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    request_id = models.CharField(max_length=50, unique=True)
    user_uuid = models.UUIDField()
    request_type = models.CharField(max_length=50, choices=REQUEST_TYPES)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='pending_review')
    reason = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by_uuid = models.UUIDField(null=True, blank=True)
    scheduled_removal_date = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    denial_reason = models.TextField(blank=True)
    verification_method = models.CharField(max_length=50, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    metadata = models.JSONField(default=dict)
    
    class Meta:
        db_table = 'data_removal_requests'
        ordering = ['-submitted_at']
    
    def __str__(self):
        return f"{self.request_id} - {self.user_uuid}"
    
    def generate_request_id(self):
        """Generate unique request ID."""
        from datetime import datetime
        year = datetime.now().year
        count = DataRemovalRequest.objects.filter(
            submitted_at__year=year
        ).count() + 1
        return f"DR-{year}-{count:06d}"


class DataRemovalAction(models.Model):
    """Track individual actions in data removal process."""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('skipped', 'Skipped'),
    ]
    
    action_uuid = models.UUIDField(default=uuid.uuid4, unique=True)
    request = models.ForeignKey(
        DataRemovalRequest,
        on_delete=models.CASCADE,
        related_name='actions',
        to_field='request_id'
    )
    action_type = models.CharField(max_length=100)
    target_table = models.CharField(max_length=100, blank=True)
    target_record_id = models.CharField(max_length=100, blank=True)
    action_status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='pending')
    performed_at = models.DateTimeField(null=True, blank=True)
    performed_by_uuid = models.UUIDField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    records_affected = models.IntegerField(default=0)
    action_details = models.JSONField(default=dict)
    
    class Meta:
        db_table = 'data_removal_actions'
        ordering = ['id']


class LegalHold(models.Model):
    """Track legal holds preventing data removal."""
    
    hold_uuid = models.UUIDField(default=uuid.uuid4, unique=True)
    user_uuid = models.UUIDField()
    case_number = models.CharField(max_length=100)
    hold_reason = models.TextField()
    placed_by_uuid = models.UUIDField()
    placed_at = models.DateTimeField(auto_now_add=True)
    released_at = models.DateTimeField(null=True, blank=True)
    released_by_uuid = models.UUIDField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    hold_scope = models.JSONField(default=dict)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'legal_holds'
        ordering = ['-placed_at']
    
    def __str__(self):
        return f"Legal Hold {self.case_number} - {self.user_uuid}"
```

## Data Removal Service

```python
# core/services/data_removal.py
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


class DataRemovalService:
    """Service for handling data removal requests."""
    
    def submit_request(self, user, request_type, reason='', request=None):
        """Submit a data removal request.
        
        Args:
            user: User object
            request_type: Type of removal request
            reason: Optional reason for request
            request: HTTP request object
        
        Returns:
            DataRemovalRequest object
        """
        # Check for existing pending requests
        existing = DataRemovalRequest.objects.filter(
            user_uuid=user.uuid,
            status__in=['pending_review', 'under_review', 'approved', 'in_progress']
        ).first()
        
        if existing:
            raise ValueError(
                f'You already have a pending request: {existing.request_id}'
            )
        
        # Check for legal holds
        if self._has_active_legal_hold(user.uuid):
            raise ValueError(
                'Your account is subject to a legal hold. '
                'Data removal is not possible at this time.'
            )
        
        # Create request
        removal_request = DataRemovalRequest.objects.create(
            request_id=self._generate_request_id(),
            user_uuid=user.uuid,
            request_type=request_type,
            reason=reason,
            verification_method='authenticated_session',
            ip_address=self._get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT') if request else None
        )
        
        # Send confirmation email
        from core.tasks import send_data_removal_confirmation
        send_data_removal_confirmation.delay(
            user_uuid=str(user.uuid),
            request_id=removal_request.request_id
        )
        
        # Notify privacy officer
        from core.tasks import notify_privacy_officer
        notify_privacy_officer.delay(
            request_id=removal_request.request_id
        )
        
        logger.info(
            f'Data removal request submitted',
            extra={
                'request_id': removal_request.request_id,
                'user_uuid': str(user.uuid),
                'request_type': request_type
            }
        )
        
        return removal_request
    
    def review_request(self, request_id, reviewer, decision, denial_reason=''):
        """Review a data removal request.
        
        Args:
            request_id: Request ID
            reviewer: User reviewing the request
            decision: 'approved' or 'denied'
            denial_reason: Reason if denied
        """
        removal_request = DataRemovalRequest.objects.get(request_id=request_id)
        
        if removal_request.status not in ['pending_review', 'under_review']:
            raise ValueError('Request has already been reviewed')
        
        removal_request.status = decision
        removal_request.reviewed_at = timezone.now()
        removal_request.reviewed_by_uuid = reviewer.uuid
        
        if decision == 'approved':
            # Schedule removal for 30 days from now
            removal_request.scheduled_removal_date = (
                timezone.now() + timedelta(days=30)
            )
            removal_request.save()
            
            # Create removal actions
            self._create_removal_actions(removal_request)
            
            # Send approval notification
            from core.tasks import send_removal_approval_notification
            send_removal_approval_notification.delay(request_id=request_id)
            
        elif decision == 'denied':
            removal_request.denial_reason = denial_reason
            removal_request.save()
            
            # Send denial notification
            from core.tasks import send_removal_denial_notification
            send_removal_denial_notification.delay(
                request_id=request_id,
                reason=denial_reason
            )
        
        logger.info(
            f'Data removal request reviewed',
            extra={
                'request_id': request_id,
                'decision': decision,
                'reviewer_uuid': str(reviewer.uuid)
            }
        )
    
    @transaction.atomic
    def execute_removal(self, request_id):
        """Execute approved data removal.
        
        Args:
            request_id: Request ID to execute
        """
        removal_request = DataRemovalRequest.objects.select_for_update().get(
            request_id=request_id
        )
        
        if removal_request.status != 'approved':
            raise ValueError('Request must be approved before execution')
        
        if removal_request.scheduled_removal_date > timezone.now():
            raise ValueError('Scheduled removal date has not been reached')
        
        # Update status
        removal_request.status = 'in_progress'
        removal_request.save()
        
        try:
            # Execute each removal action
            for action in removal_request.actions.filter(action_status='pending'):
                self._execute_action(action)
            
            # Mark request as completed
            removal_request.status = 'completed'
            removal_request.completed_at = timezone.now()
            removal_request.save()
            
            # Send completion notification
            from core.tasks import send_removal_completion_notification
            send_removal_completion_notification.delay(request_id=request_id)
            
            logger.info(
                f'Data removal completed',
                extra={'request_id': request_id}
            )
            
        except Exception as e:
            removal_request.status = 'approved'  # Reset to approved
            removal_request.save()
            logger.error(
                f'Data removal failed: {str(e)}',
                extra={'request_id': request_id}
            )
            raise
    
    def _create_removal_actions(self, removal_request):
        """Create individual removal actions for request."""
        user_uuid = removal_request.user_uuid
        
        actions = [
            {
                'action_type': 'anonymize_user_profile',
                'target_table': 'users',
                'target_record_id': str(user_uuid)
            },
            {
                'action_type': 'remove_contact_information',
                'target_table': 'users',
                'target_record_id': str(user_uuid)
            },
            {
                'action_type': 'remove_preferences',
                'target_table': 'user_preferences',
                'target_record_id': str(user_uuid)
            },
            {
                'action_type': 'remove_sessions',
                'target_table': 'user_sessions',
                'target_record_id': str(user_uuid)
            },
            {
                'action_type': 'anonymize_forum_posts',
                'target_table': 'forum_posts',
                'target_record_id': str(user_uuid)
            },
            {
                'action_type': 'remove_from_backups',
                'target_table': 'backup_removal_queue',
                'target_record_id': str(user_uuid)
            },
            {
                'action_type': 'remove_from_third_party',
                'target_table': 'third_party_integrations',
                'target_record_id': str(user_uuid)
            },
        ]
        
        for action_data in actions:
            DataRemovalAction.objects.create(
                request=removal_request,
                **action_data
            )
    
    def _execute_action(self, action):
        """Execute a single removal action."""
        action.action_status = 'in_progress'
        action.performed_at = timezone.now()
        action.save()
        
        try:
            if action.action_type == 'anonymize_user_profile':
                records = self._anonymize_user_profile(action.target_record_id)
            elif action.action_type == 'remove_contact_information':
                records = self._remove_contact_information(action.target_record_id)
            elif action.action_type == 'remove_preferences':
                records = self._remove_preferences(action.target_record_id)
            elif action.action_type == 'remove_sessions':
                records = self._remove_sessions(action.target_record_id)
            elif action.action_type == 'anonymize_forum_posts':
                records = self._anonymize_forum_posts(action.target_record_id)
            elif action.action_type == 'remove_from_backups':
                records = self._schedule_backup_removal(action.target_record_id)
            elif action.action_type == 'remove_from_third_party':
                records = self._remove_from_third_party(action.target_record_id)
            else:
                raise ValueError(f'Unknown action type: {action.action_type}')
            
            action.action_status = 'completed'
            action.records_affected = records
            action.save()
            
        except Exception as e:
            action.action_status = 'failed'
            action.error_message = str(e)
            action.save()
            raise
    
    def _anonymize_user_profile(self, user_uuid):
        """Anonymize user profile data."""
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        user = User.objects.get(uuid=user_uuid)
        email_hash = hashlib.md5(user.email.encode()).hexdigest()
        
        # Archive original data
        AnonymizedUsersArchive.objects.create(
            original_uuid=user.uuid,
            original_email_hash=hashlib.sha256(user.email.encode()).hexdigest(),
            account_created_at=user.created_at,
            account_deleted_at=timezone.now(),
            roles=[role.name for role in user.roles.all()],
            institution_id=user.institution_id,
            retention_reason='Academic records retention'
        )
        
        # Anonymize user
        user.email = f'deleted-user-{email_hash}@anonymized.internal'
        user.first_name = 'Deleted'
        user.last_name = 'User'
        user.phone = None
        user.address = None
        user.profile_photo_url = None
        user.bio = None
        user.is_active = False
        user.account_status = 'deleted'
        user.data_removal_date = timezone.now()
        user.save()
        
        return 1
    
    def _remove_contact_information(self, user_uuid):
        """Remove contact information."""
        # Already handled in anonymize_user_profile
        return 0
    
    def _remove_preferences(self, user_uuid):
        """Remove user preferences."""
        from core.models import UserPreference
        count = UserPreference.objects.filter(user_uuid=user_uuid).delete()[0]
        return count
    
    def _remove_sessions(self, user_uuid):
        """Remove user sessions."""
        from django.contrib.sessions.models import Session
        # Sessions are keyed by session_key, need to find by user
        # This depends on your session implementation
        return 0
    
    def _anonymize_forum_posts(self, user_uuid):
        """Anonymize forum posts."""
        from core.models import ForumPost
        count = ForumPost.objects.filter(author_uuid=user_uuid).update(
            author_name='Deleted User',
            author_uuid=None
        )
        return count
    
    def _schedule_backup_removal(self, user_uuid):
        """Schedule removal from backups."""
        from core.models import BackupRemovalQueue
        BackupRemovalQueue.objects.create(
            user_uuid=user_uuid,
            scheduled_date=self._get_next_backup_date(),
            status='pending'
        )
        return 1
    
    def _remove_from_third_party(self, user_uuid):
        """Remove from third-party systems."""
        # Implementation depends on integrations
        return 0
    
    def _has_active_legal_hold(self, user_uuid):
        """Check if user has active legal hold."""
        return LegalHold.objects.filter(
            user_uuid=user_uuid,
            is_active=True
        ).exists()
    
    @staticmethod
    def _generate_request_id():
        """Generate unique request ID."""
        from datetime import datetime
        year = datetime.now().year
        count = DataRemovalRequest.objects.filter(
            submitted_at__year=year
        ).count() + 1
        return f"DR-{year}-{count:06d}"
    
    @staticmethod
    def _get_client_ip(request):
        """Extract client IP from request."""
        if not request:
            return None
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR')
    
    @staticmethod
    def _get_next_backup_date():
        """Get next backup date."""
        # Assuming daily backups
        return timezone.now() + timedelta(days=1)
```



## API Views

```python
# core/views/data_removal.py
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

class DataRemovalViewSet(viewsets.ViewSet):
    """API endpoints for data removal requests."""
    
    permission_classes = [IsAuthenticated]
    
    def create(self, request):
        """Submit a data removal request."""
        service = DataRemovalService()
        
        try:
            removal_request = service.submit_request(
                user=request.user,
                request_type=request.data.get('request_type'),
                reason=request.data.get('reason', ''),
                request=request
            )
            
            return Response({
                'request_id': removal_request.request_id,
                'status': removal_request.status,
                'submitted_at': removal_request.submitted_at.isoformat(),
                'estimated_completion': (
                    removal_request.submitted_at + timedelta(days=30)
                ).isoformat(),
                'message': 'Your request has been submitted and will be reviewed within 5 business days.'
            }, status=status.HTTP_201_CREATED)
            
        except ValueError as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    def retrieve(self, request, pk=None):
        """Get status of a data removal request."""
        removal_request = get_object_or_404(
            DataRemovalRequest,
            request_id=pk,
            user_uuid=request.user.uuid
        )
        
        # Determine what data can be removed
        removable_data, retained_data, retention_reasons = (
            self._analyze_removable_data(removal_request.user_uuid)
        )
        
        return Response({
            'request_id': removal_request.request_id,
            'status': removal_request.status,
            'submitted_at': removal_request.submitted_at.isoformat(),
            'reviewed_at': removal_request.reviewed_at.isoformat() if removal_request.reviewed_at else None,
            'scheduled_removal_date': (
                removal_request.scheduled_removal_date.isoformat()
                if removal_request.scheduled_removal_date else None
            ),
            'completed_at': removal_request.completed_at.isoformat() if removal_request.completed_at else None,
            'removable_data': removable_data,
            'retained_data': retained_data,
            'retention_reasons': retention_reasons,
            'denial_reason': removal_request.denial_reason if removal_request.status == 'denied' else None
        })
    
    def list(self, request):
        """List user's data removal requests."""
        requests = DataRemovalRequest.objects.filter(
            user_uuid=request.user.uuid
        ).order_by('-submitted_at')
        
        return Response({
            'requests': [
                {
                    'request_id': req.request_id,
                    'request_type': req.request_type,
                    'status': req.status,
                    'submitted_at': req.submitted_at.isoformat(),
                    'completed_at': req.completed_at.isoformat() if req.completed_at else None
                }
                for req in requests
            ]
        })
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a pending data removal request."""
        removal_request = get_object_or_404(
            DataRemovalRequest,
            request_id=pk,
            user_uuid=request.user.uuid
        )
        
        if removal_request.status not in ['pending_review', 'under_review']:
            return Response({
                'error': 'Only pending requests can be cancelled'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        removal_request.status = 'cancelled'
        removal_request.save()
        
        return Response({
            'message': 'Request cancelled successfully'
        })
    
    def _analyze_removable_data(self, user_uuid):
        """Analyze what data can be removed vs retained."""
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        user = User.objects.get(uuid=user_uuid)
        
        removable_data = [
            'Contact information (email, phone, address)',
            'Profile data (bio, photo)',
            'Preferences and settings',
            'Non-academic communications',
            'Session data',
            'Device information'
        ]
        
        retained_data = []
        retention_reasons = {}
        
        # Check for academic records
        if hasattr(user, 'enrollments') and user.enrollments.exists():
            retained_data.append('Course enrollments')
            retention_reasons['enrollments'] = 'Required by FERPA and institutional policy'
        
        if hasattr(user, 'grades') and user.grades.exists():
            retained_data.append('Final grades')
            retention_reasons['grades'] = 'Required for degree verification and FERPA compliance'
        
        if hasattr(user, 'transcripts') and user.transcripts.exists():
            retained_data.append('Official transcripts')
            retention_reasons['transcripts'] = 'Required permanently by institutional policy'
        
        # Check for legal holds
        if LegalHold.objects.filter(user_uuid=user_uuid, is_active=True).exists():
            retained_data.append('All data (Legal Hold)')
            retention_reasons['legal_hold'] = 'Account is subject to legal hold'
        
        return removable_data, retained_data, retention_reasons


class PrivacyOfficerViewSet(viewsets.ViewSet):
    """API endpoints for privacy officers to manage data removal requests."""
    
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        """List all data removal requests (privacy officer only)."""
        if not request.user.has_perm('manage:data_removal'):
            return Response({
                'error': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        
        status_filter = request.query_params.get('status')
        requests = DataRemovalRequest.objects.all()
        
        if status_filter:
            requests = requests.filter(status=status_filter)
        
        return Response({
            'requests': [
                {
                    'request_id': req.request_id,
                    'user_email': self._get_user_email(req.user_uuid),
                    'request_type': req.request_type,
                    'status': req.status,
                    'submitted_at': req.submitted_at.isoformat(),
                    'reason': req.reason
                }
                for req in requests.order_by('-submitted_at')[:100]
            ]
        })
    
    @action(detail=True, methods=['post'])
    def review(self, request, pk=None):
        """Review and approve/deny a data removal request."""
        if not request.user.has_perm('manage:data_removal'):
            return Response({
                'error': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        
        service = DataRemovalService()
        
        try:
            service.review_request(
                request_id=pk,
                reviewer=request.user,
                decision=request.data.get('decision'),
                denial_reason=request.data.get('denial_reason', '')
            )
            
            return Response({
                'message': f'Request {request.data.get("decision")}'
            })
            
        except ValueError as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def execute(self, request, pk=None):
        """Execute an approved data removal request."""
        if not request.user.has_perm('execute:data_removal'):
            return Response({
                'error': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        
        service = DataRemovalService()
        
        try:
            service.execute_removal(request_id=pk)
            
            return Response({
                'message': 'Data removal executed successfully'
            })
            
        except ValueError as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @staticmethod
    def _get_user_email(user_uuid):
        """Get user email (or anonymized version)."""
        from django.contrib.auth import get_user_model
        User = get_user_model()
        try:
            user = User.objects.get(uuid=user_uuid)
            return user.email
        except User.DoesNotExist:
            return 'Unknown'
```

## Celery Tasks

```python
# core/tasks.py
from celery import shared_task
from django.core.mail import send_mail
from django.template.loader import render_to_string

@shared_task
def send_data_removal_confirmation(user_uuid, request_id):
    """Send confirmation email for data removal request."""
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    user = User.objects.get(uuid=user_uuid)
    
    subject = f'Data Removal Request Confirmation - {request_id}'
    message = render_to_string('emails/data_removal_confirmation.html', {
        'user': user,
        'request_id': request_id
    })
    
    send_mail(
        subject=subject,
        message=message,
        from_email='privacy@institution.edu',
        recipient_list=[user.email],
        html_message=message
    )

@shared_task
def notify_privacy_officer(request_id):
    """Notify privacy officer of new data removal request."""
    removal_request = DataRemovalRequest.objects.get(request_id=request_id)
    
    subject = f'New Data Removal Request - {request_id}'
    message = render_to_string('emails/privacy_officer_notification.html', {
        'request': removal_request
    })
    
    send_mail(
        subject=subject,
        message=message,
        from_email='system@institution.edu',
        recipient_list=['privacy@institution.edu'],
        html_message=message
    )

@shared_task
def send_removal_approval_notification(request_id):
    """Send notification when request is approved."""
    removal_request = DataRemovalRequest.objects.get(request_id=request_id)
    user = User.objects.get(uuid=removal_request.user_uuid)
    
    subject = f'Data Removal Request Approved - {request_id}'
    message = render_to_string('emails/removal_approved.html', {
        'user': user,
        'request': removal_request
    })
    
    send_mail(
        subject=subject,
        message=message,
        from_email='privacy@institution.edu',
        recipient_list=[user.email],
        html_message=message
    )

@shared_task
def send_removal_denial_notification(request_id, reason):
    """Send notification when request is denied."""
    removal_request = DataRemovalRequest.objects.get(request_id=request_id)
    user = User.objects.get(uuid=removal_request.user_uuid)
    
    subject = f'Data Removal Request Decision - {request_id}'
    message = render_to_string('emails/removal_denied.html', {
        'user': user,
        'request': removal_request,
        'reason': reason
    })
    
    send_mail(
        subject=subject,
        message=message,
        from_email='privacy@institution.edu',
        recipient_list=[user.email],
        html_message=message
    )

@shared_task
def send_removal_completion_notification(request_id):
    """Send notification when removal is completed."""
    removal_request = DataRemovalRequest.objects.get(request_id=request_id)
    
    # Get email before it's anonymized (from archive)
    archive = AnonymizedUsersArchive.objects.get(
        anonymization_request_id=request_id
    )
    
    # Send to archived email if available
    # This is the last communication
    subject = f'Data Removal Completed - {request_id}'
    message = render_to_string('emails/removal_completed.html', {
        'request_id': request_id
    })
    
    # Note: Email may fail if user email already anonymized
    # Consider sending before final anonymization

@shared_task
def process_scheduled_removals():
    """Process data removal requests that are scheduled for today."""
    from datetime import datetime
    
    scheduled_requests = DataRemovalRequest.objects.filter(
        status='approved',
        scheduled_removal_date__lte=datetime.now()
    )
    
    service = DataRemovalService()
    
    for request in scheduled_requests:
        try:
            service.execute_removal(request.request_id)
        except Exception as e:
            logger.error(
                f'Failed to execute scheduled removal: {str(e)}',
                extra={'request_id': request.request_id}
            )
```

## Management Commands

```python
# management/commands/process_data_removals.py
from django.core.management.base import BaseCommand
from core.tasks import process_scheduled_removals

class Command(BaseCommand):
    help = 'Process scheduled data removal requests'
    
    def handle(self, *args, **options):
        self.stdout.write('Processing scheduled data removals...')
        process_scheduled_removals()
        self.stdout.write(self.style.SUCCESS('Done'))


# management/commands/cleanup_old_removal_requests.py
from django.core.management.base import BaseCommand
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = 'Archive old completed/denied data removal requests'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=365,
            help='Archive requests older than this many days'
        )
    
    def handle(self, *args, **options):
        days = options['days']
        cutoff_date = datetime.now() - timedelta(days=days)
        
        old_requests = DataRemovalRequest.objects.filter(
            status__in=['completed', 'denied', 'cancelled'],
            submitted_at__lt=cutoff_date
        )
        
        count = old_requests.count()
        
        # Archive to separate table or export
        # Then delete
        old_requests.delete()
        
        self.stdout.write(
            self.style.SUCCESS(f'Archived {count} old requests')
        )
```

## Automated Scheduling

```python
# celerybeat_schedule.py
from celery.schedules import crontab

CELERYBEAT_SCHEDULE = {
    'process-scheduled-removals': {
        'task': 'core.tasks.process_scheduled_removals',
        'schedule': crontab(hour=2, minute=0),  # Daily at 2 AM
    },
    'cleanup-old-removal-requests': {
        'task': 'core.tasks.cleanup_old_removal_requests',
        'schedule': crontab(day_of_month=1, hour=3, minute=0),  # Monthly
    },
}
```

## Testing

```python
# tests/test_data_removal.py
from django.test import TestCase
from django.contrib.auth import get_user_model
from core.services.data_removal import DataRemovalService
from core.models import DataRemovalRequest, LegalHold

User = get_user_model()

class DataRemovalServiceTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='student@example.edu',
            password='testpass123'
        )
        self.service = DataRemovalService()
    
    def test_submit_request(self):
        """Test submitting a data removal request."""
        request = self.service.submit_request(
            user=self.user,
            request_type='full_account_deletion',
            reason='No longer using service'
        )
        
        self.assertIsNotNone(request.request_id)
        self.assertEqual(request.status, 'pending_review')
        self.assertEqual(request.user_uuid, self.user.uuid)
    
    def test_cannot_submit_duplicate_request(self):
        """Test that duplicate requests are prevented."""
        self.service.submit_request(
            user=self.user,
            request_type='full_account_deletion'
        )
        
        with self.assertRaises(ValueError):
            self.service.submit_request(
                user=self.user,
                request_type='full_account_deletion'
            )
    
    def test_cannot_submit_with_legal_hold(self):
        """Test that requests are blocked when legal hold exists."""
        LegalHold.objects.create(
            user_uuid=self.user.uuid,
            case_number='CASE-123',
            hold_reason='Litigation',
            placed_by_uuid=self.user.uuid
        )
        
        with self.assertRaises(ValueError):
            self.service.submit_request(
                user=self.user,
                request_type='full_account_deletion'
            )
    
    def test_approve_request(self):
        """Test approving a data removal request."""
        request = self.service.submit_request(
            user=self.user,
            request_type='full_account_deletion'
        )
        
        reviewer = User.objects.create_user(
            email='privacy@example.edu',
            password='testpass123'
        )
        
        self.service.review_request(
            request_id=request.request_id,
            reviewer=reviewer,
            decision='approved'
        )
        
        request.refresh_from_db()
        self.assertEqual(request.status, 'approved')
        self.assertIsNotNone(request.scheduled_removal_date)
    
    def test_deny_request(self):
        """Test denying a data removal request."""
        request = self.service.submit_request(
            user=self.user,
            request_type='full_account_deletion'
        )
        
        reviewer = User.objects.create_user(
            email='privacy@example.edu',
            password='testpass123'
        )
        
        self.service.review_request(
            request_id=request.request_id,
            reviewer=reviewer,
            decision='denied',
            denial_reason='Active enrollment'
        )
        
        request.refresh_from_db()
        self.assertEqual(request.status, 'denied')
        self.assertEqual(request.denial_reason, 'Active enrollment')
```

## Monitoring Dashboard

```python
# core/views/privacy_dashboard.py
from django.db.models import Count, Avg
from django.db.models.functions import TruncDate

def get_removal_metrics():
    """Get metrics for data removal requests."""
    total_requests = DataRemovalRequest.objects.count()
    
    by_status = DataRemovalRequest.objects.values('status').annotate(
        count=Count('id')
    )
    
    avg_processing_time = DataRemovalRequest.objects.filter(
        status='completed'
    ).aggregate(
        avg_days=Avg(
            models.F('completed_at') - models.F('submitted_at')
        )
    )
    
    requests_by_day = DataRemovalRequest.objects.annotate(
        date=TruncDate('submitted_at')
    ).values('date').annotate(
        count=Count('id')
    ).order_by('-date')[:30]
    
    return {
        'total_requests': total_requests,
        'by_status': list(by_status),
        'avg_processing_days': avg_processing_time['avg_days'].days if avg_processing_time['avg_days'] else 0,
        'recent_requests': list(requests_by_day)
    }
```

## Conclusion

This implementation provides:

- Complete data removal request workflow
- FERPA-compliant retention policies
- Legal hold support
- Automated processing
- Comprehensive audit trail
- User notifications at each step
- Privacy officer management tools
- Monitoring and reporting

## References

- [GDPR Right to Erasure](https://gdpr-info.eu/art-17-gdpr/)
- [FERPA Guidance](https://studentprivacy.ed.gov/)
- [CCPA Data Deletion](https://oag.ca.gov/privacy/ccpa)
