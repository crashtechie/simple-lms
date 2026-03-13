# Security Configuration Guide

**Version:** 1.0  
**Last Updated:** 2026-03-13  
**Purpose:** Secure environment variable configuration

## Overview

Simple LMS follows a **fail-fast** security model: the application will not start if required environment variables are missing. This prevents accidental deployment with insecure defaults.

## Key Principles

1. **No Default Values** - All sensitive configuration must be explicitly provided
2. **Fail-Fast** - Application fails immediately if required config is missing
3. **Explicit Configuration** - No implicit or hidden defaults
4. **Validation** - Automated checks before startup

## Required Environment Variables

All variables listed below are **REQUIRED** and have **NO DEFAULTS**:

### Django Configuration
- `DJANGO_SECRET_KEY` - Django secret key (generate with secret-gen script)
- `DJANGO_DEBUG` - Debug mode (True/False)
- `DJANGO_ALLOWED_HOSTS` - Comma-separated list of allowed hosts

### Database Configuration
- `DATABASE_URL` - Full PostgreSQL connection string
- `POSTGRES_HOST` - Database host
- `POSTGRES_PORT` - Database port
- `POSTGRES_DB` - Database name
- `POSTGRES_USER` - Database user
- `POSTGRES_PASSWORD` - Database password

### Security Keys
- `ENCRYPTION_KEY` - Fernet encryption key (generate with secret-gen script)
- `JWT_SECRET_KEY` - JWT signing key (generate with secret-gen script)

### Frontend Configuration
- `NODE_ENV` - Node environment (development/production)
- `REACT_APP_API_URL` - Backend API URL
- `REACT_APP_ENV` - React app environment

## Setup Instructions

### 1. Generate Secure Keys

```bash
python local-scripts/secret-gen/generate_secrets.py
```

This automatically generates and writes secure keys to `.env` file.

### 2. Validate Configuration

```bash
bash local-scripts/validate-env.sh
```

This checks all required variables are set and not using placeholder values.

### 3. Start Services

```bash
docker compose up
```

If any required variables are missing, services will fail to start with clear error messages.

## Security Features

- Uses `os.environ[]` instead of `os.getenv()` to fail fast
- No `:-` default syntax in docker-compose.yml
- Validation script detects placeholder values
- Clear error messages when configuration is missing

## References

- Bug Report: `bugs/resolved/011-remove-defaults.md`
- Setup Guide: `setup-guide.md`
- Secret Generation: `../../local-scripts/secret-gen/`
