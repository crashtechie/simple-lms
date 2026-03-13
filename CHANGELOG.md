# Changelog

All notable changes to the Simple LMS project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

#### Phase 1 Foundation - Infrastructure Setup (2026-03-13)

- **Docker Compose Configuration**
  - Created `docker-compose.yml` - Production-ready orchestration for all services
  - Configured PostgreSQL 17 service with health checks and persistent volumes
  - Configured backend (Django) service with proper dependencies and environment variables
  - Configured frontend (React) service with hot module replacement support
  - Configured NGINX service as reverse proxy for backend and frontend
  - Added named volumes for database persistence, static files, and media files
  - Configured service networking and inter-service communication

- **Django Application Structure**
  - Created Django project structure in `application/backend/`
  - Configured Django settings module (`config/settings.py`)
  - Created core Django apps: accounts, api, core
  - Set up Django admin interface
  - Configured static files and media handling
  - Added Django management commands support

- **React Application Structure**
  - Created React application structure in `application/frontend/`
  - Configured package.json with React 19.x dependencies
  - Set up development server configuration
  - Added TypeScript support configuration
  - Configured build and test scripts

- **Database Configuration**
  - Created database initialization scripts in `application/database/`
  - Configured PostgreSQL connection settings
  - Set up database migration structure

- **Docker Configuration**
  - Created backend Dockerfile with Python 3.11, security best practices, non-root user
  - Created frontend Dockerfile with Node.js 20, security best practices, non-root user
  - Created `.dockerignore` files for backend and frontend to optimize build context
  - Added directory creation with proper ownership in backend Dockerfile for static/media files
  - Added health checks to both Dockerfiles for container orchestration

- **NGINX Configuration**
  - Created `application/nginx/nginx.conf` - Main NGINX configuration
  - Created `application/nginx/conf.d/default.conf` - Site-specific reverse proxy configuration
  - Configured reverse proxy for backend (Django) on port 8000
  - Configured reverse proxy for frontend (React) on port 3000
  - Added security headers (X-Frame-Options, X-Content-Type-Options, X-XSS-Protection)
  - Added WebSocket support for React hot module replacement
  - Configured static and media file serving

- **Secret Generation Scripts**
  - Created individual secret generators that write directly to .env (no console exposure):
    - `generate_django_secret.py` - 64-character alphanumeric Django secret key
    - `generate_jwt_secret.py` - 64-character alphanumeric JWT secret key
    - `generate_postgres_password.py` - 32-character alphanumeric PostgreSQL password (configurable 16-128)
    - `generate_encryption_key.py` - Fernet encryption key (base64-encoded)
  - Updated `generate_secrets.py` to include PostgreSQL password generation
  - Enhanced README with comprehensive documentation for all secret generation scripts
  - All scripts support `--force` flag to regenerate existing secrets
  - All scripts detect and replace placeholder values automatically

- **Environment Validation**
  - Created `local-scripts/validate-env.sh` - Bash script to validate all required environment variables
  - Checks for missing variables, placeholder values, and proper configuration
  - Color-coded output (✓ SET, ✗ MISSING, ⚠ DEFAULT)
  - Hides sensitive values in output for security
  - Returns proper exit codes for CI/CD integration

- **Documentation**
  - Updated setup guide with Step 6: Create Docker Configuration Files
  - Added comprehensive Dockerfile documentation and explanations
  - Added NGINX configuration documentation
  - Updated all step numbers in setup guide (Step 6 became Step 7, etc.)
  - Created `SECURITY-CONFIG.md` - Security configuration guide
  - Updated secret generation README with individual script documentation
  - Added troubleshooting sections for Docker, NGINX, and configuration issues
  - Documented fail-fast security model for environment variables

- **Bug Reports**
  - Created bug report #008: Missing NGINX Configuration Files (resolved)
  - Created bug report #009: Django Settings Module Mismatch (resolved)
  - Created bug report #010: collectstatic Permission Denied (resolved)
  - Created bug report #011: Remove Default Environment Variables (resolved)
  - Resolved bug report #006: Missing Dockerfile Documentation

#### Phase 1 Foundation - Planning & Documentation (2026-03-12 to 2026-03-13)

- **Feature Documentation**
  - Created comprehensive feature specifications for Phase 1 Foundation
  - `1-infrastructure-setup.md` - Docker environment, CI/CD, project structure (16-23 hours estimated)
  - `2-authentication-system.md` - JWT auth, RBAC, session management (29-37 hours estimated)
  - `3-security-foundation.md` - Encryption, audit logging, OWASP protections (23-31 hours estimated)
  - Feature documentation README with overview and navigation

- **Deployment Documentation**
  - Created complete deployment documentation set for infrastructure setup
  - Setup guide with step-by-step instructions (30-45 min setup time)
  - Docker Compose guide with detailed service configuration
  - Environment variables reference documentation
  - CI/CD pipeline documentation for GitHub Actions
  - Troubleshooting guide with common issues and solutions
  - Architecture diagrams and system overview

- **Development Tools**
  - Created recommended tools documentation covering required and optional development tools
  - Includes installation guides for macOS, Linux, and Windows

- **Security & Configuration**
  - Created `.gitignore` with comprehensive exclusions for secrets, IDE files, build artifacts, and Kiro temporary files
  - Created `.dockerignore` for optimized Docker builds
  - Created secret generation system in `local-scripts/secret-gen/`
    - `generate_secrets.py` - Secure secret generator (writes directly to .env, no console exposure)
    - `validate_secrets.py` - Secret validator without exposing values
    - Alphanumeric-only secrets (a-z, A-Z, 0-9) for Django and JWT keys
    - Fernet format for encryption keys (required by cryptography library)
  - Added `JWT_SECRET_KEY` to `.env.example`

- **Development Container**
  - Created VS Code Dev Container configuration for consistent development environment
  - `devcontainer.json` - VS Code configuration with Python and JavaScript extensions
  - `docker-compose.yml` - Container orchestration (devcontainer + PostgreSQL)
  - `Dockerfile` - Container image with Python 3.11, Node.js 20, and development tools
  - `post-create.sh` - One-time setup script
  - `post-start.sh` - Runs on every container start
  - `init-db.sh` - PostgreSQL initialization script
  - Dev Container README with complete documentation
  - Configured to read environment variables from `.env` file
  - Includes helpful bash aliases (manage, test-backend, lint-python, etc.)

### Changed

- **Environment Configuration**
  - Enhanced `.env.example` with comprehensive headers and security warnings
  - Organized environment variables into clear sections (Django, Database, Security, Frontend)
  - Added detailed comments explaining each configuration option
  - Added frontend configuration variables (NODE_ENV, REACT_APP_API_URL, REACT_APP_ENV)
  - Improved documentation for secret generation process

- **Development Container**
  - Updated devcontainer Dockerfile to install Node.js packages individually for better error handling
  - Removed Yarn installation from npm (already available in base image)
  - Uncommented and fixed npm global package installations (TypeScript, ESLint, Prettier, Commitlint)
  - Improved error handling in package installation process

- **Documentation Updates**
  - Significantly expanded setup guide with comprehensive step-by-step instructions
  - Added detailed Docker Compose service configuration documentation
  - Enhanced troubleshooting sections with common issues and solutions
  - Updated bug tracking README with better organization and status tracking
  - Added cross-references between related documentation files

- **Security Improvements**
  - Removed all default values from `docker-compose.yml` environment variables
  - Changed Django settings to use `os.environ[]` instead of `os.getenv()` for fail-fast behavior
  - Updated `.env` and `.env.example` with comprehensive headers and security warnings
  - Organized environment variables into clear sections (Django, Database, Security, Frontend)
  - Made `DEBUG` default to `False` for safety (only `True` if explicitly set)

- **Django Configuration**
  - Updated `application/backend/config/settings.py` to conditionally include `STATICFILES_DIRS`
  - Added security comments explaining fail-fast approach
  - Removed defaults for `SECRET_KEY` and `ALLOWED_HOSTS` (must be provided via .env)

- **Docker Configuration**
  - Updated backend Dockerfile to create static, staticfiles, and media directories with proper ownership
  - Added `JWT_SECRET_KEY` to backend environment variables in docker-compose.yml
  - Removed all `:-` default value syntax from docker-compose.yml

- **Documentation Updates**
  - Updated setup guide to version 1.1
  - Removed duplicate sections from setup guide (Steps 8-12 were duplicated)
  - Updated secret generation README to reflect secure behavior (no console output)
  - Enhanced `.env.example` with clear documentation and generation instructions

- Updated devcontainer configuration to use `.env` file for environment variables
- Removed hardcoded environment variables from `docker-compose.yml` and `devcontainer.json`
- Updated `post-create.sh` to check for `.env` file and guide users to generate secrets
- Removed obsolete `version` field from `.devcontainer/docker-compose.yml` (Docker Compose V2)
- Modified Dockerfile to remove Yarn apt repository (installing via npm instead)
- Changed npm package installation to individual commands for better error handling

### Fixed

- **Bug #006**: Missing Dockerfile Documentation - Added comprehensive Dockerfile creation steps to setup guide
- **Bug #008**: Missing NGINX Configuration Files - Created nginx.conf and default.conf with full documentation
- **Bug #009**: Django Settings Module Mismatch - Fixed DJANGO_SETTINGS_MODULE environment variable
- **Bug #010**: collectstatic Permission Denied - Fixed directory ownership in backend Dockerfile
- **Bug #011**: Remove Default Environment Variables - Removed all defaults for fail-fast security
- Fixed Yarn GPG key issue in devcontainer Dockerfile by removing apt repository
- Updated all documentation to use Docker Compose V2 syntax (`docker compose` not `docker-compose`)
- Fixed duplicate sections in setup guide documentation

### Security

- **Fail-Fast Configuration**: Application now fails immediately if required environment variables are missing
- **No Default Secrets**: Removed all default values for sensitive configuration
- **Alphanumeric Secrets**: Django, JWT, and PostgreSQL secrets use only a-z, A-Z, 0-9 for compatibility
- **No Console Exposure**: All secret generation scripts write directly to .env without printing to console
- **Validation**: Created automated validation script to check configuration before startup
- **Directory Permissions**: Fixed file system permissions for non-root Django user in containers

---

## Version History

### Phase 1: Foundation (Current)
- **Status**: In Progress - Planning & Setup
- **Timeline**: Weeks 1-14
- **Focus**: Infrastructure, authentication, security foundation

### Future Phases
- Phase 2: Core Features (Weeks 15-37)
- Phase 3: Advanced Features (Weeks 38-65)
- Phase 4: Production Ready (Weeks 66-82)

---

## Notes

- All dates are in YYYY-MM-DD format
- Estimated hours are provided for feature specifications
- This project follows incremental spec-driven development methodology
- Security and compliance (FERPA, WCAG 2.2 AA) are mandatory from day one
