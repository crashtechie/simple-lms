# Simple LMS

An open-source Learning Management System built with security, accessibility, and modern development practices at its core.

## Overview

Simple LMS is designed to provide educational institutions with a robust, secure, and compliant platform for managing academic programs, courses, and content delivery. The system follows microservices architecture principles and emphasizes security-first, test-driven development.

## Core Principles

- Security-first and test-driven development
- Least privilege access control
- Microservices architecture with single responsibility pattern
- Compliance with FERPA and WCAG 2.2 standards
- Adherence to ITIL, ISO, and COBIT frameworks
- Open standards and semantic versioning

## Key Features

### Access Management
- Multi-provider Single Sign-On (SSO) integration
- Role-based access control for system, program, and course administrators
- Granular permission management

### Program & Course Management
- Program and term structure administration
- Course content creation and provisioning
- Third-party vendor integration for content delivery

### API Support
- RESTful API
- GraphQL API
- SOAP API

### Operational Excellence
- Feature flag system for controlled rollouts
- Rapid rollback capabilities
- Industry-standard error handling with role-appropriate messaging
- Comprehensive logging and monitoring

## Technology Stack

### Frontend
- React 19.x
- NGINX 1.28.x (Web Server)

### Backend
- Django 6.2.x (Application Server)

### Database
- PostgreSQL 17.x

### Infrastructure
- Docker Engine 29.x.x
- Docker Compose 5.x.x

## Development

### Prerequisites
- Docker Engine 29.x.x or later
- Docker Compose 5.x.x or later
- Git

### Getting Started

```bash
# Clone the repository
git clone <repository-url>
cd simple-lms

# Start the development environment
docker-compose up
```

### Development Environment

The project uses Docker containers to provide a consistent, versioned development environment. Container images are tagged with semantic versions to ensure reproducibility.

### CI/CD Pipeline

The project utilizes GitHub Actions for continuous integration and deployment, including:
- Automated testing
- Code quality checks
- Security scanning
- Automated deployments

## Standards & Compliance

### Regulatory Compliance
- FERPA (Family Educational Rights and Privacy Act)
- WCAG 2.2 (Web Content Accessibility Guidelines)

### Development Standards
- Software Development Life Cycle (SDLC) best practices
- Test-driven development (TDD)
- ITIL, ISO, and COBIT frameworks

## Contributing

We welcome contributions! Please ensure all contributions:
- Include appropriate tests
- Follow security best practices
- Maintain WCAG 2.2 compliance
- Adhere to the project's coding standards

## Versioning

This project uses [Semantic Versioning](https://semver.org/) for release management.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contact

For questions or inquiries, contact: dsmith.techie+simple-lms@gmail.com

## Support

For technical issues and feature requests, please use the GitHub issue tracker.
