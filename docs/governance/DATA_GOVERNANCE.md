# Data Governance Policy

## Overview

This document establishes the framework for managing data assets within Simple LMS, ensuring data quality, security, privacy, and compliance with regulatory requirements.

## Data Governance Framework

### Principles

- **Data Quality**: Accurate, complete, and timely data
- **Data Security**: Protection against unauthorized access
- **Data Privacy**: Respect for individual privacy rights
- **Data Compliance**: Adherence to FERPA and other regulations
- **Data Accessibility**: Appropriate access for authorized users
- **Data Lifecycle**: Proper management from creation to deletion

## Data Classification

### Classification Levels

#### Public Data
- **Definition**: Information intended for public consumption
- **Examples**: Course catalogs, public announcements
- **Protection**: Basic integrity controls
- **Access**: Unrestricted
- **Test Data**: Can be marked as test data for testing purposes

#### Internal Data
- **Definition**: Business information for internal use
- **Examples**: Internal documentation, system configurations
- **Protection**: Access controls, encryption in transit
- **Access**: Authenticated users
- **Test Data**: Can be marked as test data for testing purposes

#### Confidential Data
- **Definition**: Sensitive business information
- **Examples**: Financial data, strategic plans
- **Protection**: Strong access controls, encryption at rest and in transit
- **Access**: Need-to-know basis
- **Test Data**: Must not contain real confidential information; use synthetic data

#### Restricted Data (FERPA Protected)
- **Definition**: Student education records and PII
- **Examples**: Student grades, transcripts, personal information
- **Protection**: Strongest controls, encryption, audit logging
- **Access**: Strictly controlled, logged, and monitored
- **Test Data**: Must NEVER contain real student data; use only synthetic test data

### Classification Guidelines

- Data owners must classify all data assets
- Classification reviewed annually
- Classification labels applied to all systems
- Training provided on classification standards

## Data Ownership and Stewardship

### Data Owners

**Responsibilities:**
- Define data classification
- Approve access requests
- Ensure data quality
- Define retention policies
- Authorize data sharing
- Approve test data creation and usage

**Roles:**
- System Administrator: System configuration data
- Program Administrator: Program and course data
- Registrar: Student academic records
- IT Director: Technical infrastructure data
- QA Manager: Test data and test accounts

### Data Stewards

**Responsibilities:**
- Implement data policies
- Monitor data quality
- Manage data access
- Maintain data documentation
- Report data issues

### Data Custodians

**Responsibilities:**
- Implement technical controls
- Manage data storage
- Perform backups
- Execute retention policies
- Monitor system security

## Data Quality Management

### Data Quality Dimensions

- **Accuracy**: Data correctly represents reality
- **Completeness**: All required data is present
- **Consistency**: Data is uniform across systems
- **Timeliness**: Data is current and available when needed
- **Validity**: Data conforms to defined formats and rules
- **Uniqueness**: No unnecessary duplication

### Data Quality Standards

- Validation rules for all data inputs
- Regular data quality assessments
- Data cleansing procedures
- Error correction processes
- Quality metrics and reporting

### Data Quality Monitoring

- Automated data quality checks
- Regular data audits
- Quality dashboards
- Issue tracking and resolution
- Continuous improvement

## Data Security

### Security Controls

#### Access Controls
- Role-based access control (RBAC)
- Principle of least privilege
- Multi-factor authentication
- Regular access reviews
- Immediate revocation upon termination

#### Encryption
- AES-256 encryption at rest
- TLS 1.3 for data in transit
- Encrypted backups
- Secure key management
- Regular encryption audits

#### Monitoring
- Comprehensive audit logging with UUID tracking
- Real-time security monitoring
- Anomaly detection via UUID pattern analysis
- Security incident response
- Regular security assessments
- User session tracking from login to logout
- JWT token lifecycle monitoring

### Data Loss Prevention

- Data classification enforcement
- Endpoint protection
- Email filtering
- USB device controls
- Cloud access security

## Data Privacy

### Privacy Principles

- **Transparency**: Clear communication about data use
- **Purpose Limitation**: Data used only for stated purposes
- **Data Minimization**: Collect only necessary data
- **Accuracy**: Maintain accurate data
- **Storage Limitation**: Retain data only as long as needed
- **Integrity and Confidentiality**: Secure data processing
- **Accountability**: Demonstrate compliance

### FERPA Compliance

#### Student Rights
- Right to inspect and review records
- Right to request amendments
- Right to consent to disclosures
- Right to file complaints

#### Institutional Responsibilities
- Maintain accurate records
- Protect student privacy
- Provide access to records
- Obtain consent for disclosures
- Maintain disclosure logs

#### Directory Information
- Define directory information
- Provide opt-out mechanism
- Honor opt-out requests
- Annual notification to students

### Consent Management

- Clear consent mechanisms
- Granular consent options
- Easy consent withdrawal
- Consent audit trail
- Regular consent review

## Data Lifecycle Management

### Data Creation

- Data validation at entry
- Quality checks
- Proper classification
- Metadata assignment
- Ownership assignment
- Test data flagging (if applicable)
- Account type tracking for audit purposes

### Data Storage

- Appropriate storage based on classification
- Encryption requirements
- Backup procedures
- Redundancy for critical data
- Storage optimization

### Data Usage

- Access controls enforced
- Usage monitoring
- Audit logging
- Purpose limitation
- Data sharing controls

### Data Archival

- Archival criteria
- Archival procedures
- Archive access controls
- Archive integrity verification
- Archive retention periods

### Data Deletion

- Secure deletion methods
- Deletion verification
- Deletion logging
- Legal hold considerations
- Backup purging
- Test data cleanup (automated for data older than retention period)
- User-requested data removal (see Data Removal on Request section)

## Data Retention

### Retention Schedules

#### Student Academic Records
- **Transcripts**: Permanent
- **Grade Records**: Permanent
- **Course Enrollments**: 7 years after graduation
- **Financial Aid Records**: 5 years after award year
- **Disciplinary Records**: 7 years after resolution

#### System Data
- **Audit Logs**: 7 years
- **System Logs**: 1 year
- **Backup Data**: 90 days
- **Performance Metrics**: 2 years
- **Test Data**: 30 days (automatically purged)
- **Test Accounts**: 90 days (automatically purged if inactive)

#### Business Records
- **Financial Records**: 7 years
- **Contracts**: 7 years after expiration
- **Correspondence**: 3 years
- **Reports**: 5 years

### Legal Holds

- Suspend normal retention during litigation
- Document legal hold scope
- Notify relevant personnel
- Monitor compliance
- Release hold when appropriate

## Data Sharing

### Internal Data Sharing

- Documented business need
- Appropriate access controls
- Data sharing agreements
- Usage monitoring
- Regular access reviews

### External Data Sharing

- FERPA compliance verification
- Data sharing agreements
- Security requirements
- Audit rights
- Breach notification requirements

### Third-Party Vendors

- Vendor security assessment
- Data processing agreements
- FERPA compliance requirements
- Regular vendor audits
- Incident notification requirements

## Data Breach Response

### Breach Detection

- Security monitoring
- Anomaly detection
- User reporting
- Vendor notification
- Regular security assessments

### Breach Response

1. **Containment**: Isolate affected systems
2. **Assessment**: Determine scope and impact
3. **Notification**: Notify affected parties as required
4. **Remediation**: Fix vulnerabilities
5. **Documentation**: Document incident and response
6. **Review**: Post-incident review and improvement

### Notification Requirements

- FERPA notification within reasonable time
- State law compliance
- Affected individuals notification
- Regulatory notification
- Public disclosure if required

## Data Governance Roles

### Data Governance Committee

**Composition:**
- IT Director (Chair)
- Registrar
- Legal Counsel
- Security Officer
- Privacy Officer
- System Administrators

**Responsibilities:**
- Establish data policies
- Resolve data issues
- Approve data sharing
- Monitor compliance
- Review incidents

### Chief Data Officer (CDO)

**Responsibilities:**
- Overall data governance
- Policy development
- Compliance oversight
- Data strategy
- Stakeholder communication

### Privacy Officer

**Responsibilities:**
- Privacy compliance
- FERPA compliance
- Privacy training
- Privacy assessments
- Incident response

### Security Officer

**Responsibilities:**
- Data security
- Access controls
- Security monitoring
- Incident response
- Security training

## Account Type Management

### Account Types

Simple LMS supports three account types:

#### Standard Accounts
- Regular user accounts for students, staff, and instructors
- Subject to all security and compliance requirements
- Full FERPA protections apply
- Normal audit logging and retention

#### Service Accounts
- Automated accounts for API integrations and system processes
- API key or certificate-based authentication
- Extended audit logging for traceability
- Must have designated owner/responsible party
- API keys must be rotated every 90 days
- Cannot access UI portals
- Special monitoring and alerting

#### Test Accounts
- Accounts for testing and development purposes
- Clearly marked to prevent confusion with production data
- All data created is automatically marked as test data
- Not subject to FERPA protections
- Should not exist in production environment
- Automatic expiration and cleanup (90 days)
- Must not contain real student information

### Account Type Governance

- Account type must be assigned at creation
- Account type changes must be logged and approved
- Service accounts require documented business justification
- Test accounts must be approved by QA Manager
- Regular audits of account types and usage
- Automated cleanup of expired test accounts

## Test Data Management

### Test Data Requirements

#### Test Data Creation
- Must be clearly marked with `is_test_data` flag
- Must not contain real student information
- Must use synthetic or anonymized data
- Automatically flagged when created by test accounts
- Can be manually flagged by authorized users

#### Test Data Usage
- Used for testing, development, and training
- Excluded from production reports by default
- Visually distinguished in user interfaces
- Separate test data environments recommended
- Test data should not be mixed with production data

#### Test Data Retention
- Test data older than 30 days automatically purged
- Test accounts inactive for 90 days automatically deleted
- Manual cleanup available for administrators
- Audit logs of test data creation retained per policy

#### Test Data Security
- Test data must not contain real PII
- Test data access still requires authentication
- Test data creation and deletion logged
- Test data excluded from backups (optional)

### Test Data Compliance

- Test data is NOT subject to FERPA protections
- Test data must be clearly labeled in all systems
- Test data must be excluded from compliance reports
- Test accounts must not access production student data
- Regular audits to ensure no real data in test records

### Compliance Monitoring

- Regular compliance assessments
- Automated compliance checks
- Policy compliance reviews
- Training compliance tracking
- Incident tracking

### Auditing

- Annual data governance audit
- Quarterly access reviews
- Regular security audits
- FERPA compliance audits
- Third-party assessments

### Reporting

- Compliance dashboards
- Audit findings reports
- Incident reports
- Metrics and KPIs
- Executive summaries

## Data Removal on Request

### Overview

Simple LMS provides mechanisms for users to request removal of their personal data in compliance with privacy regulations and institutional policies. This section defines the procedures, timelines, and limitations for data removal requests.

### Types of Data Removal Requests

#### 1. Account Deletion Request
Complete removal of user account and associated personal data.

#### 2. Partial Data Removal Request
Removal of specific data elements while maintaining account.

#### 3. Right to be Forgotten Request
Comprehensive removal of personal data across all systems.

#### 4. Data Correction Request
Update or correct inaccurate personal information.

### Eligibility and Limitations

#### Who Can Request Data Removal

- **Current Students**: Can request removal after withdrawal or graduation
- **Former Students**: Can request removal subject to retention requirements
- **Staff/Faculty**: Can request removal after employment termination
- **Applicants**: Can request removal if not enrolled
- **Parents/Guardians**: Can request on behalf of dependent students

#### Legal and Regulatory Limitations

**FERPA Requirements:**
- Transcripts and final grades must be retained permanently
- Academic records must be retained per institutional policy
- Disciplinary records must be retained for specified periods
- Financial aid records must be retained per federal requirements

**Institutional Requirements:**
- Records subject to legal holds cannot be deleted
- Records required for accreditation must be retained
- Records needed for degree verification must be retained
- Financial records must be retained per policy

**What Can Be Removed:**
- Contact information (email, phone, address)
- Optional profile information
- User-generated content (posts, comments)
- Preferences and settings
- Non-essential activity logs
- Marketing communications data

**What Cannot Be Removed:**
- Official transcripts
- Final course grades
- Degree conferral records
- Financial transaction records
- Records under legal hold
- Records required for accreditation

### Data Removal Request Process

#### Step 1: Request Submission

**Submission Methods:**
- Online form: `/account/data-removal-request`
- Email: privacy@institution.edu
- Written request: Privacy Officer, [Address]

**Required Information:**
- Full name
- Student/Employee ID
- Email address
- Date of birth (for verification)
- Type of removal requested
- Reason for request (optional)
- Preferred contact method

#### Step 2: Identity Verification

**Verification Requirements:**
- Multi-factor authentication for online requests
- Government-issued ID for email/written requests
- Security questions for phone requests
- Notarized authorization for third-party requests

**Verification Timeline:**
- Online requests: Immediate (if authenticated)
- Email requests: 2-3 business days
- Written requests: 5-7 business days

#### Step 3: Request Review

**Review Process:**
- Privacy Officer reviews request
- Determines what data can be removed
- Identifies retention requirements
- Checks for legal holds
- Assesses impact on institutional records

**Review Timeline:**
- Standard requests: 5 business days
- Complex requests: 15 business days
- Requests requiring legal review: 30 business days

#### Step 4: User Notification

**Notification Contents:**
- What data will be removed
- What data must be retained (with reasons)
- Timeline for removal
- Impact on account access
- Right to appeal decision

**Notification Timeline:**
- Within 5 business days of review completion

#### Step 5: Data Removal Execution

**Removal Process:**
- Automated removal of eligible data
- Manual review of complex cases
- Verification of removal completion
- Documentation of removal actions
- Notification to user upon completion

**Removal Timeline:**
- Simple requests: 30 days from approval
- Complex requests: 60 days from approval
- Requests requiring coordination: 90 days from approval

#### Step 6: Verification and Documentation

**Verification Steps:**
- Confirm data removed from production systems
- Confirm data removed from backups (next backup cycle)
- Confirm data removed from archives
- Document removal in audit log
- Provide confirmation to user

### Data Removal Categories

#### Personal Identifiable Information (PII)

**Removable:**
- Current email address (replaced with anonymized email)
- Phone numbers
- Mailing addresses
- Emergency contact information
- Profile photos
- Social media links
- Personal website URLs

**Retained:**
- Name (in academic records)
- Student ID number
- Date of birth (in academic records)
- Historical email (for audit trail)

#### Academic Data

**Removable:**
- Course preferences
- Saved searches
- Bookmarks
- Draft assignments (not submitted)
- Personal notes
- Calendar entries

**Retained:**
- Official transcripts
- Final grades
- Degree information
- Course enrollments
- Submitted assignments
- Academic standing records

#### Communication Data

**Removable:**
- Private messages (with consent of all parties)
- Forum posts (replaced with "User Deleted")
- Comments (replaced with "User Deleted")
- Email preferences
- Notification settings

**Retained:**
- Official communications (grade notifications, etc.)
- Communications related to disciplinary actions
- Communications required for legal purposes

#### System Data

**Removable:**
- Login history (after retention period)
- Session data
- Device information
- Browser preferences
- UI customizations
- Feature flags

**Retained:**
- Audit logs (anonymized after retention period)
- Security incident logs
- Access logs (anonymized after retention period)
- Compliance logs

### Anonymization vs. Deletion

#### When to Anonymize

- Data required for statistical purposes
- Data needed for research
- Data required for system integrity
- Data in audit logs after retention period

#### Anonymization Methods

**Pseudonymization:**
- Replace name with "Former User [ID]"
- Replace email with "deleted-user-[hash]@anonymized.internal"
- Remove all direct identifiers
- Retain minimal data for system function

**Aggregation:**
- Include in aggregate statistics only
- Remove individual-level data
- Maintain data utility for analytics

#### When to Delete

- Data not required for legal/regulatory purposes
- Data past retention period
- Data not needed for system operation
- User-generated content (with exceptions)

### Special Cases

#### Deceased Users

**Process:**
- Requires death certificate
- Authorized representative must request
- Academic records retained per policy
- Personal data can be removed
- Memorial options available (if requested by family)

#### Minors

**Process:**
- Parent/guardian can request on behalf of minor
- Requires proof of guardianship
- Same limitations apply
- Special consideration for educational records

#### Former Employees

**Process:**
- Can request after employment termination
- Employment records retained per policy
- Personal data can be removed
- Professional credentials retained for verification

#### Legal Disputes

**Process:**
- Data under legal hold cannot be removed
- Request placed on hold until resolution
- User notified of hold status
- Automatic processing after hold lifted

### Technical Implementation

#### Database Operations

```sql
-- Anonymize user data
UPDATE users 
SET 
    email = 'deleted-user-' || MD5(email) || '@anonymized.internal',
    first_name = 'Deleted',
    last_name = 'User',
    phone = NULL,
    address = NULL,
    date_of_birth = NULL,
    profile_photo_url = NULL,
    bio = NULL,
    data_removal_date = CURRENT_TIMESTAMP,
    account_status = 'deleted'
WHERE uuid = '[user_uuid]'
AND NOT EXISTS (
    SELECT 1 FROM legal_holds 
    WHERE user_uuid = users.uuid 
    AND is_active = TRUE
);

-- Remove optional data
DELETE FROM user_preferences WHERE user_uuid = '[user_uuid]';
DELETE FROM user_sessions WHERE user_uuid = '[user_uuid]';
DELETE FROM user_devices WHERE user_uuid = '[user_uuid]';
DELETE FROM user_notifications WHERE user_uuid = '[user_uuid]';

-- Anonymize forum posts
UPDATE forum_posts 
SET 
    author_name = 'Deleted User',
    author_uuid = NULL
WHERE author_uuid = '[user_uuid]';

-- Anonymize audit logs (after retention period)
UPDATE audit_logs
SET 
    user_email = 'anonymized',
    ip_address = NULL,
    user_agent = NULL
WHERE user_uuid = '[user_uuid]'
AND created_at < CURRENT_DATE - INTERVAL '7 years';
```

#### Backup Removal

```python
# core/data_removal.py
def schedule_backup_removal(user_uuid):
    """Schedule removal from backups on next backup cycle.
    
    Args:
        user_uuid: UUID of user to remove
    """
    BackupRemovalQueue.objects.create(
        user_uuid=user_uuid,
        scheduled_date=get_next_backup_date(),
        status='pending'
    )
    
    # Backups are immutable, so removal happens by:
    # 1. Marking user data for exclusion in future backups
    # 2. Removing from backup restore procedures
    # 3. Purging old backups per retention schedule
```

#### Third-Party Data Removal

```python
# core/data_removal.py
def remove_from_third_party_systems(user_uuid):
    """Remove user data from integrated third-party systems.
    
    Args:
        user_uuid: UUID of user to remove
    """
    user = User.objects.get(uuid=user_uuid)
    
    # Email service provider
    if settings.EMAIL_PROVIDER_API:
        email_service.remove_subscriber(user.email)
    
    # Analytics platforms
    if settings.ANALYTICS_ENABLED:
        analytics_service.delete_user_data(user_uuid)
    
    # Learning tools integrations
    for integration in user.lti_integrations.all():
        integration.request_data_removal(user_uuid)
    
    # Log all third-party removals
    log_third_party_removal(user_uuid, 'all_systems')
```

### Data Removal Request API

#### Submit Request

```http
POST /api/v1/privacy/data-removal-request
Authorization: Bearer {user_jwt}
Content-Type: application/json

{
  "request_type": "full_account_deletion",
  "reason": "No longer using the service",
  "confirmation": true
}

Response 200:
{
  "request_id": "DR-2026-001234",
  "status": "pending_review",
  "submitted_at": "2026-03-12T10:00:00Z",
  "estimated_completion": "2026-04-11T10:00:00Z",
  "message": "Your request has been submitted and will be reviewed within 5 business days."
}
```

#### Check Request Status

```http
GET /api/v1/privacy/data-removal-request/{request_id}
Authorization: Bearer {user_jwt}

Response 200:
{
  "request_id": "DR-2026-001234",
  "status": "approved",
  "submitted_at": "2026-03-12T10:00:00Z",
  "reviewed_at": "2026-03-15T14:30:00Z",
  "scheduled_removal_date": "2026-04-11T10:00:00Z",
  "removable_data": [
    "Contact information",
    "Profile data",
    "Preferences",
    "Non-academic communications"
  ],
  "retained_data": [
    "Official transcript",
    "Final grades",
    "Degree information"
  ],
  "retention_reasons": {
    "transcript": "Required by FERPA and institutional policy",
    "grades": "Required for degree verification"
  }
}
```

### User Interface

#### Data Removal Request Form

```jsx
// pages/DataRemovalRequest.jsx
const DataRemovalRequest = () => {
  const [requestType, setRequestType] = useState('full_account_deletion');
  const [reason, setReason] = useState('');
  const [understanding, setUnderstanding] = useState(false);
  
  return (
    <div className="data-removal-request">
      <h1>Data Removal Request</h1>
      
      <div className="warning-box" role="alert">
        <strong>Important:</strong> Some data must be retained for legal and 
        regulatory compliance. Your official academic records, including 
        transcripts and final grades, will be retained permanently.
      </div>
      
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="request-type">Request Type</label>
          <select
            id="request-type"
            value={requestType}
            onChange={(e) => setRequestType(e.target.value)}
          >
            <option value="full_account_deletion">
              Full Account Deletion
            </option>
            <option value="partial_data_removal">
              Partial Data Removal
            </option>
            <option value="data_correction">
              Data Correction
            </option>
          </select>
        </div>
        
        <div className="form-group">
          <label htmlFor="reason">Reason (Optional)</label>
          <textarea
            id="reason"
            value={reason}
            onChange={(e) => setReason(e.target.value)}
            rows={4}
            placeholder="Help us understand why you're requesting data removal..."
          />
        </div>
        
        <div className="form-group">
          <label>
            <input
              type="checkbox"
              checked={understanding}
              onChange={(e) => setUnderstanding(e.target.checked)}
              required
            />
            I understand that:
            <ul>
              <li>My official academic records will be retained</li>
              <li>This action cannot be undone</li>
              <li>I will lose access to my account</li>
              <li>The process may take up to 30 days</li>
            </ul>
          </label>
        </div>
        
        <button type="submit" disabled={!understanding}>
          Submit Request
        </button>
      </form>
    </div>
  );
};
```

### Monitoring and Reporting

#### Data Removal Metrics

```sql
-- Monthly data removal requests report
SELECT 
    DATE_TRUNC('month', submitted_at) as month,
    request_type,
    COUNT(*) as total_requests,
    AVG(EXTRACT(EPOCH FROM (completed_at - submitted_at))/86400) as avg_days_to_complete,
    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed,
    SUM(CASE WHEN status = 'denied' THEN 1 ELSE 0 END) as denied,
    SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) as pending
FROM data_removal_requests
WHERE submitted_at >= DATE_TRUNC('year', CURRENT_DATE)
GROUP BY DATE_TRUNC('month', submitted_at), request_type
ORDER BY month DESC, request_type;
```

#### Compliance Reporting

- Monthly summary of data removal requests
- Average processing time
- Denial reasons and frequency
- User satisfaction surveys
- Audit trail of all removals

### Training Requirements

**Privacy Officer:**
- FERPA compliance training
- Data removal procedures
- Legal hold management
- User communication

**Technical Staff:**
- Data removal implementation
- Backup management
- Third-party coordination
- Verification procedures

**Support Staff:**
- Request intake procedures
- User communication
- Escalation procedures
- Documentation requirements

### Appeals Process

#### When Users Can Appeal

- Request denied
- Insufficient data removed
- Timeline not met
- Disagreement with retention

#### Appeal Submission

- Submit within 30 days of decision
- Provide additional information
- Explain disagreement
- Request specific review

#### Appeal Review

- Reviewed by Privacy Officer and Legal Counsel
- Decision within 15 business days
- Final decision communicated in writing
- External complaint options provided

### Contact Information

**Data Removal Requests:**
- **Email**: privacy@institution.edu
- **Online Form**: /account/data-removal-request
- **Phone**: 1-800-XXX-XXXX
- **Mail**: Privacy Officer, [Address]

**Appeals:**
- **Email**: privacy-appeals@institution.edu
- **Subject**: Data Removal Appeal - [Request ID]

## Training and Awareness

### Required Training

- Data governance overview
- FERPA compliance
- Data security
- Privacy principles
- Incident reporting

### Training Schedule

- Initial training for new employees
- Annual refresher training
- Role-specific training
- Ad-hoc training for policy updates

## Contact

For data governance questions:
- **Email**: dsmith.techie+simple-lms@gmail.com
- **Subject**: [DATA GOVERNANCE] Your question

## References

- [FERPA Regulations](https://www2.ed.gov/policy/gen/guid/fpco/ferpa/index.html)
- [NIST Data Management Framework](https://www.nist.gov/)
- [ISO/IEC 27001](https://www.iso.org/isoiec-27001-information-security.html)
