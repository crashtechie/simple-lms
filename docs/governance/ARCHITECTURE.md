# Architecture Governance

## Overview

This document defines the architectural principles, patterns, and governance for Simple LMS. All architectural decisions must align with these guidelines.

## Architectural Principles

### 1. Security First

- Security considerations in every design decision
- Defense in depth strategy
- Least privilege access control
- Secure by default configuration
- Regular security assessments

### 2. Microservices Architecture

- Single responsibility per service
- Loose coupling between services
- Independent deployment capability
- Service autonomy
- API-first design

### 3. Scalability and Performance

- Horizontal scalability
- Stateless services where possible
- Efficient resource utilization
- Performance monitoring
- Load balancing

### 4. Reliability and Resilience

- Fault tolerance
- Graceful degradation
- Circuit breakers
- Retry mechanisms
- Health checks

### 5. Maintainability

- Clean code principles
- Comprehensive documentation
- Automated testing
- Continuous integration
- Code reviews

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Load Balancer                        │
└─────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┴───────────────────┐
        │                                       │
┌───────▼────────┐                    ┌────────▼────────┐
│   NGINX        │                    │   NGINX         │
│   (Frontend)   │                    │   (Frontend)    │
└───────┬────────┘                    └────────┬────────┘
        │                                      │
        │         ┌────────────────────────────┘
        │         │
┌───────▼─────────▼────────────────────────────────────┐
│              API Gateway                              │
└───────┬───────────────────────────┬──────────────────┘
        │                           │
┌───────▼────────┐         ┌────────▼─────────┐
│   Django       │         │   Django         │
│   (Backend)    │         │   (Backend)      │
└───────┬────────┘         └────────┬─────────┘
        │                           │
        └───────────┬───────────────┘
                    │
        ┌───────────▼───────────┐
        │   PostgreSQL          │
        │   (Database)          │
        └───────────────────────┘
```

### Component Architecture

#### Frontend Layer
- React 19.x single-page application
- NGINX 1.28.x web server
- Static asset serving
- Client-side routing
- State management

#### API Layer
- RESTful API
- GraphQL API
- SOAP API (legacy support)
- API versioning
- Rate limiting

#### Application Layer
- Django 6.2.x application server
- Business logic implementation
- Authentication and authorization
- Data validation
- Service orchestration

#### Data Layer
- PostgreSQL 17.x database
- Data persistence
- Transaction management
- Query optimization
- Backup and recovery

## Design Patterns

### Mandatory Patterns

#### 1. Repository Pattern
- Abstract data access logic
- Centralize data access code
- Enable unit testing with mocks
- Support multiple data sources

#### 2. Service Layer Pattern
- Encapsulate business logic
- Coordinate application activities
- Manage transactions
- Enforce business rules

#### 3. Factory Pattern
- Object creation abstraction
- Dependency injection
- Configuration-based instantiation
- Testability

#### 4. Observer Pattern
- Event-driven architecture
- Loose coupling
- Asynchronous processing
- Notification system

### Recommended Patterns

- Strategy Pattern for algorithms
- Decorator Pattern for feature enhancement
- Adapter Pattern for third-party integration
- Command Pattern for operations
- Chain of Responsibility for request handling

## API Design Standards

### RESTful API Guidelines

#### Resource Naming
- Use nouns, not verbs
- Use plural for collections
- Use kebab-case for URLs
- Hierarchical structure

```
GET    /api/v1/courses
GET    /api/v1/courses/{id}
POST   /api/v1/courses
PUT    /api/v1/courses/{id}
DELETE /api/v1/courses/{id}
GET    /api/v1/courses/{id}/students
```

#### HTTP Methods
- GET: Retrieve resources
- POST: Create resources
- PUT: Update resources (full)
- PATCH: Update resources (partial)
- DELETE: Remove resources

#### Status Codes
- 200: Success
- 201: Created
- 204: No Content
- 400: Bad Request
- 401: Unauthorized
- 403: Forbidden
- 404: Not Found
- 500: Internal Server Error

#### Versioning
- URL versioning: `/api/v1/`
- Maintain backward compatibility
- Deprecation notices
- Migration guides

### GraphQL API Guidelines

#### Schema Design
- Clear type definitions
- Descriptive field names
- Proper relationships
- Input validation

#### Query Optimization
- Avoid N+1 queries
- Use DataLoader
- Implement pagination
- Set query depth limits

### SOAP API Guidelines

#### WSDL Definition
- Clear service definitions
- Comprehensive documentation
- Version management
- Error handling

## Database Design Standards

### Schema Design

#### Normalization
- Follow 3NF minimum
- Denormalize for performance when justified
- Document denormalization decisions

#### Naming Conventions
- snake_case for tables and columns
- Singular table names
- Descriptive column names
- Consistent prefixes for related tables

#### Indexing Strategy
- Index foreign keys
- Index frequently queried columns
- Composite indexes for multi-column queries
- Monitor index usage

### Migration Management

#### Migration Guidelines
- One logical change per migration
- Reversible migrations
- Test migrations thoroughly
- Document complex migrations

#### Migration Process
```bash
# Create migration
python manage.py makemigrations

# Review migration
python manage.py sqlmigrate app_name migration_name

# Apply migration
python manage.py migrate

# Rollback if needed
python manage.py migrate app_name previous_migration
```

## Security Architecture

### Authentication

- Multi-provider SSO support
- OAuth 2.0 / SAML 2.0
- JWT token-based authentication with 1-hour expiration
- Automatic token renewal for active sessions
- Universal Unique Identifier (UUID) for user tracking across entire session lifecycle
- Session management with UUID correlation
- Multi-factor authentication

#### User Session Tracking

Each user is assigned a Universal Unique Identifier (UUID) that tracks their journey through the system:

- **UUID Assignment**: Generated at registration or first login
- **Session Lifecycle**: UUID tracks user from login through logout
- **JWT Integration**: UUID embedded in JWT token claims
- **Token Expiration**: JWT tokens expire after 1 hour
- **Automatic Renewal**: Active sessions automatically receive renewed tokens
- **Audit Trail**: All user actions logged with UUID for complete traceability
- **Security**: UUID enables session monitoring and anomaly detection

#### JWT Token Management

```json
{
  "user_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": 12345,
  "email": "user@example.com",
  "roles": ["student"],
  "entry_point": "student",
  "account_type": "standard",
  "iat": 1234567890,
  "exp": 1234571490,
  "session_id": "sess_abc123"
}
```

- **Token Lifetime**: 1 hour (3600 seconds)
- **Renewal Window**: Last 5 minutes of token validity
- **Renewal Process**: Automatic for active sessions
- **Revocation**: Immediate on logout or security events
- **Refresh Tokens**: Optional for extended sessions
- **Entry Point**: Tracks portal used for login (student/staff/admin)
- **Account Type**: Identifies account as standard, service, or test

#### Account Types

**Standard Accounts:**
- Regular user accounts (students, staff, instructors)
- Password-based authentication
- Normal session timeout (1 hour)
- Full FERPA protections

**Service Accounts:**
- Automated accounts for API integrations
- API key or certificate-based authentication
- Extended session timeout (configurable)
- Special audit logging
- Cannot access UI portals
- Must have designated owner

**Test Accounts:**
- Accounts for testing and development
- Clearly marked in all interfaces
- All created data marked as test data
- Not subject to FERPA protections
- Automatic expiration (90 days)
- Should not exist in production

#### Portal-Based Access Control

Users access the system through role-specific entry points:

- **Student Portal**: `https://example.institution.com/student`
  - Accessible by users with 'student' role
  - JWT token includes `"entry_point": "student"`
  - All requests validated against student portal paths

- **Staff Portal**: `https://example.institution.com/staff`
  - Accessible by users with 'instructor', 'staff', or 'admin' roles
  - JWT token includes `"entry_point": "staff"`
  - All requests validated against staff portal paths

Entry point validation prevents cross-portal access and ensures proper audit trails.

### Authorization

- Role-based access control (RBAC)
- Granular permissions
- Resource-level authorization
- Attribute-based access control (ABAC)

### Data Protection

- Encryption at rest (AES-256)
- Encryption in transit (TLS 1.3)
- Secure key management
- Data masking for sensitive fields
- Audit logging

## Performance Standards

### Response Time Targets

- API endpoints: < 200ms (p95)
- Page load: < 2s (p95)
- Database queries: < 100ms (p95)
- Background jobs: Based on priority

### Scalability Requirements

- Horizontal scaling capability
- Stateless application design
- Database connection pooling
- Caching strategy
- Load balancing

### Caching Strategy

- Redis for session storage
- Application-level caching
- Database query caching
- CDN for static assets
- Cache invalidation strategy

## Monitoring and Observability

### Logging

- Structured logging (JSON)
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Centralized log aggregation
- Log retention policy
- PII redaction in logs
- User UUID tracking in all log entries
- Session correlation via UUID and session_id

#### User Activity Logging

All user actions are logged with UUID for complete traceability:

```json
{
  "timestamp": "2026-03-12T10:30:00Z",
  "level": "INFO",
  "user_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "session_id": "sess_abc123",
  "entry_point": "student",
  "account_type": "standard",
  "action": "course_enrollment",
  "resource": "course_12345",
  "is_test_data": false,
  "ip_address": "192.168.1.100",
  "user_agent": "Mozilla/5.0..."
}
```

**Account Types in Logs:**
- `standard` - Regular user accounts
- `service` - Automated/API service accounts
- `test` - Test accounts for development and QA

**Test Data Tracking:**
- All actions involving test data are flagged with `is_test_data: true`
- Test data logs can be filtered for reporting and compliance
- Service account actions are specially monitored for security

### Metrics

- Application metrics
- Infrastructure metrics
- Business metrics
- Custom metrics
- Real-time dashboards

### Tracing

- Distributed tracing
- Request correlation IDs
- Performance profiling
- Bottleneck identification

### Alerting

- Proactive monitoring
- Threshold-based alerts
- Anomaly detection
- On-call rotation
- Incident response

## Deployment Architecture

### Containerization

- Docker containers
- Immutable infrastructure
- Container orchestration
- Resource limits
- Health checks

### CI/CD Pipeline

- Automated testing
- Security scanning
- Code quality checks
- Automated deployment
- Rollback capability

### Environment Strategy

- Development
- Testing/QA
- Staging
- Production
- Environment parity

## Architecture Decision Records (ADR)

### ADR Process

1. **Proposal**: Document proposed change
2. **Discussion**: Team review and feedback
3. **Decision**: Approve or reject
4. **Implementation**: Execute decision
5. **Review**: Evaluate outcomes

### ADR Template

```markdown
# ADR-XXX: Title

## Status
[Proposed | Accepted | Deprecated | Superseded]

## Context
What is the issue we're addressing?

## Decision
What is the change we're proposing?

## Consequences
What becomes easier or harder as a result?

## Alternatives Considered
What other options were evaluated?
```

## Technology Stack Governance

### Approved Technologies

#### Frontend
- React 19.x
- TypeScript (recommended)
- NGINX 1.28.x

#### Backend
- Django 6.2.x
- Python 3.11+
- Django REST Framework

#### Database
- PostgreSQL 17.x

#### Infrastructure
- Docker Engine 29.x.x
- Docker Compose 5.x.x
- GitHub Actions

### Technology Evaluation

New technologies must be evaluated for:
- Security implications
- Maintenance burden
- Community support
- License compatibility
- Team expertise
- Integration complexity

## Compliance Architecture

### FERPA Compliance

- Data access controls
- Audit logging
- Data encryption
- Consent management
- Data retention

### WCAG 2.2 Compliance

- Semantic HTML
- ARIA attributes
- Keyboard navigation
- Screen reader support
- Color contrast

## Contact

For architecture-related questions:
- **Email**: dsmith.techie+simple-lms@gmail.com
- **Subject**: [ARCHITECTURE] Your question

## References

- [Microservices Patterns](https://microservices.io/patterns/)
- [12-Factor App](https://12factor.net/)
- [REST API Design](https://restfulapi.net/)
- [GraphQL Best Practices](https://graphql.org/learn/best-practices/)
