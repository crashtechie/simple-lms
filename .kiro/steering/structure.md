# Project Structure

## Repository Organization

```
simple-lms/
├── application/          # Application code
│   ├── backend/         # Django backend services
│   │   └── tests/       # Backend test suites
│   ├── database/        # Database schemas and migrations
│   │   └── tests/       # Database test suites
│   └── frontend/        # React frontend application
│       └── tests/       # Frontend test suites
├── docs/                # Documentation
│   ├── design/          # Design documents and specifications
│   ├── governance/      # Governance and compliance docs
│   ├── planning/        # Planning and concept documents
│   │   └── project_plan/  # Development plan and methodology
│   │       ├── phases/    # Phase-specific plans and tracking
│   │       └── templates/ # Standardized documentation templates
│   └── wiki/            # Project wiki content
└── .kiro/               # Kiro configuration
    ├── specs/           # Feature specifications (spec-driven development)
    └── steering/        # AI assistant steering rules
```

## Directory Conventions

### Application Layer

**backend/** - Django application server
- Microservices architecture with single responsibility
- Service layer for business logic
- Repository pattern for data access
- API implementations (REST, GraphQL, SOAP)

**frontend/** - React single-page application
- Functional components with hooks
- Client-side routing
- State management
- Accessibility-first UI components

**database/** - Database layer
- PostgreSQL schemas
- Migration files (one logical change per migration)
- Seed data and fixtures
- Database-specific tests

### Documentation Layer

**docs/design/** - Technical design documents
- Architecture specifications
- Feature designs
- Integration patterns
- System diagrams

**docs/governance/** - Governance documentation
- ARCHITECTURE.md - Architectural principles and patterns
- CONTRIBUTING.md - Contribution guidelines
- SECURITY.md - Security policies
- COMPLIANCE.md - Regulatory compliance
- DATA_GOVERNANCE.md - Data handling policies

**docs/planning/** - Planning artifacts
- Concept documents
- Project plan and roadmap
- Development methodology
- Phase-specific planning and tracking

## Naming Conventions

### Files and Directories
- Use snake_case for Python files
- Use kebab-case for URLs and API endpoints
- Use PascalCase for React components
- Use lowercase with hyphens for directories when appropriate

### Database
- snake_case for tables and columns
- Singular table names
- Descriptive column names
- Consistent prefixes for related tables

### API Resources
- Plural nouns for collections
- kebab-case for multi-word resources
- Hierarchical structure for nested resources
- Example: `/api/v1/courses/{id}/students`

## Code Organization Patterns

### Backend Structure
- Models: Data layer (Repository Pattern)
- Views/ViewSets: API endpoints
- Serializers: Data transformation
- Services: Business logic (Service Layer Pattern)
- Utils: Shared utilities
- Tests: Comprehensive test coverage

### Frontend Structure
- Components: Reusable UI components
- Pages: Route-level components
- Services: API client logic
- Hooks: Custom React hooks
- Utils: Shared utilities
- Tests: Component and integration tests

## Test Organization

### Test Location
- Tests live in `tests/` subdirectories within each application layer
- Mirror the structure of the code being tested
- Separate unit, integration, and e2e tests

### Test Naming
- Descriptive test names explaining what is being tested
- Follow pattern: `test_<functionality>_<scenario>_<expected_result>`
- Example: `test_user_login_with_invalid_credentials_returns_401`

## Configuration Management

### Environment-Specific Config
- Use environment variables for configuration
- Never commit secrets or credentials
- Docker Compose for local development
- Separate configs for dev/test/staging/prod

### Feature Flags
- Centralized feature flag management
- Enable controlled rollouts
- Support rapid rollback

## Migration Strategy

### Database Migrations
- One logical change per migration
- Reversible migrations required
- Test migrations thoroughly before committing
- Document complex migrations

### Code Migrations
- Maintain backward compatibility
- Deprecation notices before removal
- Migration guides for breaking changes

## Documentation Standards

### Code Documentation
- Docstrings for all public functions/classes
- Inline comments for complex logic
- README files in major directories
- API documentation auto-generated

### Architecture Documentation
- Keep docs/governance/ up to date
- Document architectural decisions (ADRs)
- Maintain design documents for major features
- Update diagrams when architecture changes

## Security Considerations

### Sensitive Data
- Never commit credentials, API keys, or secrets
- Use .gitignore for sensitive files
- PII redaction in logs
- Encryption for data at rest and in transit

### Access Control
- Least privilege principle
- Role-based access control (RBAC)
- Audit logging with UUID tracking
- Portal-based entry point validation
