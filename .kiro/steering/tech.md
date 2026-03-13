# Technology Stack

## Core Technologies

### Frontend
- React 19.x (functional components with hooks)
- NGINX 1.28.x (web server)
- TypeScript recommended for type safety

### Backend
- Django 6.2.x (application server)
- Python 3.11+
- Django REST Framework for APIs

### Database
- PostgreSQL 17.x

### Infrastructure
- Docker Engine 29.x.x
- Docker Compose 5.x.x
- GitHub Actions (CI/CD)

## Common Commands

### Development Environment

```bash
# Start development environment
docker-compose up

# Stop environment
docker-compose down
```

### Testing

```bash
# Backend tests
docker-compose exec backend python manage.py test

# Frontend tests
docker-compose exec frontend npm test

# Coverage report
docker-compose exec backend coverage run --source='.' manage.py test
docker-compose exec backend coverage report
```

### Database Migrations

```bash
# Create migration
python manage.py makemigrations

# Review migration SQL
python manage.py sqlmigrate app_name migration_name

# Apply migrations
python manage.py migrate

# Rollback migration
python manage.py migrate app_name previous_migration
```

## API Standards

### REST API
- URL versioning: `/api/v1/`
- Resource naming: plural nouns, kebab-case
- Standard HTTP methods and status codes
- Response time target: <200ms (p95)

### GraphQL API
- Clear type definitions
- DataLoader for N+1 prevention
- Pagination required
- Query depth limits enforced

### SOAP API
- Legacy support only
- WSDL definitions required
- Version management mandatory

## Design Patterns (Mandatory)

- Repository Pattern for data access
- Service Layer Pattern for business logic
- Factory Pattern for object creation
- Observer Pattern for events

## Security Standards

### Authentication
- JWT tokens with 1-hour expiration
- Automatic token renewal for active sessions
- UUID tracking for all users
- Multi-provider SSO (OAuth 2.0, SAML 2.0)

### Data Protection
- Encryption at rest: AES-256
- Encryption in transit: TLS 1.3
- PII redaction in logs
- Audit logging with UUID correlation

## Performance Targets

- API endpoints: <200ms (p95)
- Page load: <2s (p95)
- Database queries: <100ms (p95)
- Minimum 80% test coverage

## Code Quality

- Follow PEP 8 for Python
- Use type hints in Python code
- Structured logging (JSON format)
- Security scanning in CI/CD
- Static analysis tools required
