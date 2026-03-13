# Changelog

All notable changes to the Simple LMS project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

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

- Updated devcontainer configuration to use `.env` file for environment variables
- Removed hardcoded environment variables from `docker-compose.yml` and `devcontainer.json`
- Updated `post-create.sh` to check for `.env` file and guide users to generate secrets
- Removed obsolete `version` field from `.devcontainer/docker-compose.yml` (Docker Compose V2)
- Modified Dockerfile to remove Yarn apt repository (installing via npm instead)
- Changed npm package installation to individual commands for better error handling

### Fixed

- Fixed Yarn GPG key issue in devcontainer Dockerfile by removing apt repository
- Updated all documentation to use Docker Compose V2 syntax (`docker compose` not `docker-compose`)

### In Progress

- Troubleshooting devcontainer build issues with npm package installation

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
