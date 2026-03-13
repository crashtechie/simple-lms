# Environment Variables Reference

**Version:** 1.0  
**Last Updated:** 2026-03-12  
**Milestone:** 1.1 Infrastructure Setup

## Overview

This document provides a complete reference for all environment variables used in Simple LMS. Environment variables are used to configure the application for different environments (development, testing, staging, production) without changing code.

## Configuration File

Environment variables are stored in `.env` file in the project root:

```bash
# Copy example file
cp .env.example .env

# Edit with your values
vim .env
```

**Security:** Never commit `.env` file to version control. It's included in `.gitignore`.

## Complete .env.example

```bash
# ============================================================================
# Simple LMS Environment Variables
# ============================================================================
# Copy this file to .env and update with your values
# Never commit .env to version control

# ============================================================================
# DJANGO CONFIGURATION
# ============================================================================

# Django Secret Key (REQUIRED)
# Generate with: python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
DJANGO_SECRET_KEY=your-secret-key-here-change-in-production

# Django Debug Mode
# Set to False in production
DJANGO_DEBUG=True

# Allowed Hosts (comma-separated)
# Add your domain names in production
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0

# Django Settings Module
# Options: config.settings.development, config.settings.test, config.settings.production
DJANGO_SETTINGS_MODULE=config.settings.development

# CORS Allowed Origins (comma-separated)
DJANGO_CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================

# Database URL (PostgreSQL)
# Format: postgresql://user:password@host:port/database
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/simple_lms

# PostgreSQL Host
POSTGRES_HOST=postgres

# PostgreSQL Port
POSTGRES_PORT=5432

# PostgreSQL Database Name
POSTGRES_DB=simple_lms

# PostgreSQL User
POSTGRES_USER=postgres

# PostgreSQL Password
POSTGRES_PASSWORD=postgres

# ============================================================================
# SECURITY CONFIGURATION
# ============================================================================

# Encryption Key for Field-Level Encryption (REQUIRED)
# Generate with: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
ENCRYPTION_KEY=generate-a-secure-32-byte-key-here

# JWT Secret Key (REQUIRED)
# Generate with: openssl rand -base64 32
JWT_SECRET_KEY=generate-a-secure-jwt-secret-key

# JWT Token Expiration (in seconds)
# Default: 3600 (1 hour)
JWT_EXPIRATION=3600

# JWT Refresh Window (in seconds)
# Default: 300 (5 minutes before expiration)
JWT_REFRESH_WINDOW=300

# ============================================================================
# FRONTEND CONFIGURATION
# ============================================================================

# Node Environment
# Options: development, production, test
NODE_ENV=development

# React App API URL
REACT_APP_API_URL=http://localhost:8000

# React App Environment
REACT_APP_ENV=development

# Enable File Watching in Docker
CHOKIDAR_USEPOLLING=true

# ============================================================================
# EMAIL CONFIGURATION (Optional for Phase 1)
# ============================================================================

# Email Backend
# Options: django.core.mail.backends.console.EmailBackend (dev), django.core.mail.backends.smtp.EmailBackend (prod)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend

# SMTP Configuration (for production)
EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@example.com
EMAIL_HOST_PASSWORD=your-email-password
DEFAULT_FROM_EMAIL=noreply@simple-lms.example.com

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

# Log Level
# Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL=DEBUG

# Log Format
# Options: json, text
LOG_FORMAT=json

# ============================================================================
# DEVELOPMENT FLAGS
# ============================================================================

# Development Mode
DEVELOPMENT=True

# Python Unbuffered Output
PYTHONUNBUFFERED=1

# Python Don't Write Bytecode
PYTHONDONTWRITEBYTECODE=1

# ============================================================================
# TESTING CONFIGURATION
# ============================================================================

# Test Database Name
TEST_DATABASE_NAME=test_simple_lms

# ============================================================================
# FEATURE FLAGS (Optional for Phase 1)
# ============================================================================

# Feature flags for controlled rollouts
FEATURE_AUTHENTICATION_ENABLED=True
FEATURE_REGISTRATION_ENABLED=True

# ============================================================================
# MONITORING & OBSERVABILITY (Optional for Phase 1)
# ============================================================================

# Sentry DSN (for error tracking)
SENTRY_DSN=

# Sentry Environment
SENTRY_ENVIRONMENT=development

# ============================================================================
# EXTERNAL SERVICES (Optional for Phase 1)
# ============================================================================

# AWS Configuration (for S3 media storage)
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_STORAGE_BUCKET_NAME=
AWS_S3_REGION_NAME=us-east-1

# Redis Configuration (for caching and sessions)
REDIS_URL=redis://redis:6379/0

# ============================================================================
# END OF CONFIGURATION
# ============================================================================
```

## Variable Reference

### Django Configuration

#### DJANGO_SECRET_KEY
- **Type:** String (required)
- **Purpose:** Cryptographic signing key for Django
- **Default:** None (must be set)
- **Security:** Keep secret, never commit
- **Generate:**
  ```bash
  python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
  ```
- **Example:** `django-insecure-abc123xyz789...`

#### DJANGO_DEBUG
- **Type:** Boolean
- **Purpose:** Enable/disable debug mode
- **Default:** `False`
- **Development:** `True`
- **Production:** `False` (CRITICAL)
- **Impact:** Shows detailed error pages, disables caching

#### DJANGO_ALLOWED_HOSTS
- **Type:** Comma-separated string
- **Purpose:** Allowed host headers for security
- **Default:** Empty (blocks all hosts)
- **Development:** `localhost,127.0.0.1,0.0.0.0`
- **Production:** Your domain names
- **Example:** `simple-lms.com,www.simple-lms.com`

#### DJANGO_SETTINGS_MODULE
- **Type:** String
- **Purpose:** Python path to settings module
- **Options:**
  - `config.settings.development` - Development settings
  - `config.settings.test` - Testing settings
  - `config.settings.production` - Production settings
- **Default:** `config.settings.development`

#### DJANGO_CORS_ALLOWED_ORIGINS
- **Type:** Comma-separated string
- **Purpose:** Allowed origins for CORS requests
- **Development:** `http://localhost:3000,http://127.0.0.1:3000`
- **Production:** Your frontend domain
- **Example:** `https://app.simple-lms.com`

### Database Configuration

#### DATABASE_URL
- **Type:** String (required)
- **Purpose:** Complete database connection string
- **Format:** `postgresql://user:password@host:port/database`
- **Development:** `postgresql://postgres:postgres@postgres:5432/simple_lms`
- **Production:** Use managed database URL
- **Security:** Keep password secret

#### POSTGRES_HOST
- **Type:** String
- **Purpose:** PostgreSQL server hostname
- **Development:** `postgres` (Docker service name)
- **Production:** Database server hostname or IP
- **Default:** `localhost`

#### POSTGRES_PORT
- **Type:** Integer
- **Purpose:** PostgreSQL server port
- **Default:** `5432`
- **Standard:** Don't change unless necessary

#### POSTGRES_DB
- **Type:** String
- **Purpose:** Database name
- **Default:** `simple_lms`
- **Testing:** `test_simple_lms`
- **Naming:** Use snake_case

#### POSTGRES_USER
- **Type:** String
- **Purpose:** Database username
- **Development:** `postgres`
- **Production:** Create dedicated user with limited privileges
- **Security:** Don't use superuser in production

#### POSTGRES_PASSWORD
- **Type:** String (required)
- **Purpose:** Database password
- **Development:** `postgres`
- **Production:** Strong, randomly generated password
- **Security:** Keep secret, rotate regularly
- **Generate:**
  ```bash
  openssl rand -base64 32
  ```

### Security Configuration

#### ENCRYPTION_KEY
- **Type:** String (required)
- **Purpose:** Key for field-level encryption (AES-256)
- **Format:** Base64-encoded 32-byte key
- **Security:** CRITICAL - Keep secret, backup securely
- **Generate:**
  ```bash
  python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
  ```
- **Rotation:** Plan for key rotation strategy

#### JWT_SECRET_KEY
- **Type:** String (required)
- **Purpose:** Secret key for signing JWT tokens
- **Security:** Keep secret, never commit
- **Generate:**
  ```bash
  openssl rand -base64 32
  ```
- **Length:** Minimum 32 characters

#### JWT_EXPIRATION
- **Type:** Integer (seconds)
- **Purpose:** JWT token expiration time
- **Default:** `3600` (1 hour)
- **Range:** 900-7200 (15 minutes to 2 hours)
- **Security:** Shorter is more secure

#### JWT_REFRESH_WINDOW
- **Type:** Integer (seconds)
- **Purpose:** Time before expiration to allow refresh
- **Default:** `300` (5 minutes)
- **Calculation:** Should be < JWT_EXPIRATION

### Frontend Configuration

#### NODE_ENV
- **Type:** String
- **Purpose:** Node.js environment
- **Options:** `development`, `production`, `test`
- **Default:** `development`
- **Impact:** Affects build optimizations

#### REACT_APP_API_URL
- **Type:** String (URL)
- **Purpose:** Backend API base URL
- **Development:** `http://localhost:8000`
- **Production:** Your API domain
- **Example:** `https://api.simple-lms.com`
- **Note:** Must start with `REACT_APP_` to be available in React

#### REACT_APP_ENV
- **Type:** String
- **Purpose:** Application environment identifier
- **Options:** `development`, `staging`, `production`
- **Usage:** Feature flags, analytics

#### CHOKIDAR_USEPOLLING
- **Type:** Boolean
- **Purpose:** Enable file watching in Docker
- **Development:** `true`
- **Production:** Not needed
- **Impact:** Enables hot-reload in containers

### Email Configuration

#### EMAIL_BACKEND
- **Type:** String (Python path)
- **Purpose:** Django email backend
- **Development:** `django.core.mail.backends.console.EmailBackend`
- **Production:** `django.core.mail.backends.smtp.EmailBackend`
- **Testing:** `django.core.mail.backends.locmem.EmailBackend`

#### EMAIL_HOST
- **Type:** String
- **Purpose:** SMTP server hostname
- **Examples:** `smtp.gmail.com`, `smtp.sendgrid.net`
- **Required:** Only in production

#### EMAIL_PORT
- **Type:** Integer
- **Purpose:** SMTP server port
- **Options:** `25`, `465` (SSL), `587` (TLS)
- **Recommended:** `587` (TLS)

#### EMAIL_USE_TLS
- **Type:** Boolean
- **Purpose:** Use TLS encryption
- **Recommended:** `True`
- **Security:** Always use encryption

#### EMAIL_HOST_USER
- **Type:** String
- **Purpose:** SMTP authentication username
- **Security:** Keep secret

#### EMAIL_HOST_PASSWORD
- **Type:** String
- **Purpose:** SMTP authentication password
- **Security:** Keep secret, use app-specific password

#### DEFAULT_FROM_EMAIL
- **Type:** String (email address)
- **Purpose:** Default sender email
- **Example:** `noreply@simple-lms.com`
- **Format:** Valid email address

### Logging Configuration

#### LOG_LEVEL
- **Type:** String
- **Purpose:** Minimum log level to record
- **Options:** `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`
- **Development:** `DEBUG`
- **Production:** `INFO` or `WARNING`
- **Impact:** Affects log volume

#### LOG_FORMAT
- **Type:** String
- **Purpose:** Log output format
- **Options:** `json`, `text`
- **Development:** `text` (human-readable)
- **Production:** `json` (machine-parseable)
- **Monitoring:** JSON for log aggregation

### Development Flags

#### DEVELOPMENT
- **Type:** Boolean
- **Purpose:** Enable development-specific features
- **Development:** `True`
- **Production:** `False`
- **Impact:** Debug toolbar, verbose errors

#### PYTHONUNBUFFERED
- **Type:** Boolean (as integer)
- **Purpose:** Disable Python output buffering
- **Value:** `1` (enabled)
- **Impact:** Real-time log output in Docker

#### PYTHONDONTWRITEBYTECODE
- **Type:** Boolean (as integer)
- **Purpose:** Don't create .pyc files
- **Value:** `1` (enabled)
- **Impact:** Cleaner development environment

## Environment-Specific Configurations

### Development (.env.development)

```bash
DJANGO_DEBUG=True
DJANGO_SETTINGS_MODULE=config.settings.development
LOG_LEVEL=DEBUG
DEVELOPMENT=True
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

### Testing (.env.test)

```bash
DJANGO_DEBUG=False
DJANGO_SETTINGS_MODULE=config.settings.test
LOG_LEVEL=WARNING
DEVELOPMENT=False
POSTGRES_DB=test_simple_lms
EMAIL_BACKEND=django.core.mail.backends.locmem.EmailBackend
```

### Production (.env.production)

```bash
DJANGO_DEBUG=False
DJANGO_SETTINGS_MODULE=config.settings.production
LOG_LEVEL=INFO
DEVELOPMENT=False
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
# All secrets from secure vault
```

## Security Best Practices

### 1. Never Commit Secrets

```bash
# .gitignore includes
.env
.env.*
!.env.example
```

### 2. Use Strong Secrets

```bash
# Generate strong secrets
openssl rand -base64 32
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 3. Rotate Secrets Regularly

- Database passwords: Every 90 days
- API keys: Every 180 days
- Encryption keys: Plan rotation strategy

### 4. Use Secrets Management

**Development:**
- `.env` file (gitignored)

**Production:**
- AWS Secrets Manager
- HashiCorp Vault
- Azure Key Vault
- Google Secret Manager

### 5. Principle of Least Privilege

- Use dedicated database users
- Limit permissions
- Separate credentials per environment

## Validation

### Check Required Variables

```bash
# Run validation script
python scripts/validate_env.py
```

### Manual Validation

```python
# In Django shell
from django.conf import settings

# Check secret key
assert settings.SECRET_KEY != 'your-secret-key-here'

# Check debug mode
assert not settings.DEBUG  # In production

# Check database
assert settings.DATABASES['default']['NAME'] == 'simple_lms'
```

## Troubleshooting

### Variable Not Found

**Error:** `KeyError: 'VARIABLE_NAME'`

**Solution:**
1. Check `.env` file exists
2. Verify variable name spelling
3. Restart services: `docker-compose restart`

### Variable Not Loading

**Error:** Variable has default value instead of .env value

**Solution:**
1. Check `.env` file location (project root)
2. Verify no spaces around `=`
3. Restart Docker Compose: `docker-compose down && docker-compose up`

### Invalid Value

**Error:** `ValueError: invalid literal`

**Solution:**
1. Check value format (string, integer, boolean)
2. Remove quotes if not needed
3. Check for trailing spaces

## References

- Django Settings: https://docs.djangoproject.com/en/stable/ref/settings/
- Twelve-Factor App: https://12factor.net/config
- Docker Compose Environment: https://docs.docker.com/compose/environment-variables/

---

**Document Version:** 1.0  
**Last Updated:** 2026-03-12  
**Next Review:** After Milestone 1.1 completion
