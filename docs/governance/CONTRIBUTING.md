# Contributing to Simple LMS

Thank you for your interest in contributing to Simple LMS! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

- [Getting Started](#getting-started)
- [Development Process](#development-process)
- [Code Standards](#code-standards)
- [Testing Requirements](#testing-requirements)
- [Security Guidelines](#security-guidelines)
- [Accessibility Requirements](#accessibility-requirements)
- [Pull Request Process](#pull-request-process)
- [Commit Message Guidelines](#commit-message-guidelines)

## Getting Started

### Prerequisites

- Docker Engine 29.x.x or later
- Docker Compose 5.x.x or later
- Git
- Familiarity with React, Django, and PostgreSQL

### Setting Up Development Environment

```bash
# Fork and clone the repository
git clone https://github.com/YOUR_USERNAME/simple-lms.git
cd simple-lms

# Start development environment
docker-compose up

# Run tests
docker-compose exec backend python manage.py test
docker-compose exec frontend npm test
```

## Development Process

### 1. Find or Create an Issue

- Check existing issues before starting work
- For new features, create an issue for discussion first
- For bugs, provide reproduction steps and environment details

### 2. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/bug-description
```

Branch naming conventions:
- `feature/` - New features
- `fix/` - Bug fixes
- `docs/` - Documentation updates
- `refactor/` - Code refactoring
- `test/` - Test additions or modifications

### 3. Make Changes

Follow the code standards and testing requirements outlined below.

## Code Standards

### General Principles

- Follow security-first development practices
- Apply least privilege principle
- Use single responsibility pattern
- Write self-documenting code with clear naming
- Keep functions and methods focused and concise

### Frontend (React)

- Use functional components with hooks
- Follow React 19.x best practices
- Implement proper error boundaries
- Use TypeScript for type safety (if applicable)
- Follow accessibility guidelines (WCAG 2.2)

### Backend (Django)

- Follow Django 6.2.x conventions
- Use Django REST Framework for API endpoints
- Implement proper authentication and authorization
- Follow PEP 8 style guide
- Use type hints where appropriate

### Database

- Write efficient queries
- Use migrations for schema changes
- Index appropriately for performance
- Follow normalization principles

## Testing Requirements

### Test-Driven Development

All contributions must include appropriate tests:

- **Unit Tests**: Test individual functions and methods
- **Integration Tests**: Test component interactions
- **API Tests**: Test all API endpoints
- **Accessibility Tests**: Verify WCAG 2.2 compliance

### Test Coverage

- Maintain minimum 80% code coverage
- All new features must include tests
- Bug fixes must include regression tests

### Running Tests

```bash
# Backend tests
docker-compose exec backend python manage.py test

# Frontend tests
docker-compose exec frontend npm test

# Coverage report
docker-compose exec backend coverage run --source='.' manage.py test
docker-compose exec backend coverage report
```

## Security Guidelines

### Security Requirements

- Never commit secrets, API keys, or credentials
- Use environment variables for configuration
- Implement proper input validation and sanitization
- Follow OWASP Top 10 guidelines
- Use parameterized queries to prevent SQL injection
- Implement proper authentication and authorization checks

### Security Review

- All PRs undergo security review
- Use static analysis tools
- Report security vulnerabilities privately to dsmith.techie+simple-lms@gmail.com

## Accessibility Requirements

### WCAG 2.2 Compliance

All UI contributions must meet WCAG 2.2 Level AA standards:

- Provide text alternatives for non-text content
- Ensure keyboard navigation works properly
- Maintain sufficient color contrast ratios
- Support screen readers
- Provide clear focus indicators
- Use semantic HTML elements

### Testing Accessibility

- Test with keyboard navigation only
- Use screen reader testing (NVDA, JAWS, VoiceOver)
- Run automated accessibility checks
- Verify color contrast ratios

## Pull Request Process

### Before Submitting

1. Ensure all tests pass
2. Update documentation as needed
3. Add entries to CHANGELOG.md
4. Verify accessibility compliance
5. Run security checks
6. Ensure code follows style guidelines

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] Manual testing completed

## Compliance
- [ ] WCAG 2.2 compliance verified
- [ ] Security review completed
- [ ] FERPA compliance maintained

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests pass locally
- [ ] CHANGELOG.md updated
```

### Review Process

1. Automated CI/CD checks must pass
2. At least one maintainer approval required
3. Security review for sensitive changes
4. Accessibility review for UI changes

## Commit Message Guidelines

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `test`: Test additions or modifications
- `chore`: Build process or auxiliary tool changes
- `security`: Security-related changes

### Examples

```
feat(auth): add multi-provider SSO support

Implement SSO integration with SAML and OAuth2 providers.
Includes role mapping and session management.

Closes #123
```

```
fix(api): prevent SQL injection in course search

Add parameterized queries and input validation to course
search endpoint.

Security: Addresses potential SQL injection vulnerability
```

## Questions?

If you have questions about contributing, please:
- Check existing documentation
- Review closed issues and PRs
- Open a discussion issue
- Contact the maintainers at dsmith.techie+simple-lms@gmail.com

Thank you for contributing to Simple LMS!
