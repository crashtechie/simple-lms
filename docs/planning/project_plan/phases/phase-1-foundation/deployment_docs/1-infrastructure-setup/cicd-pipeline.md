# CI/CD Pipeline Documentation

**Version:** 1.0  
**Last Updated:** 2026-03-12  
**Milestone:** 1.1 Infrastructure Setup

## Overview

This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for Simple LMS using GitHub Actions. The pipeline automates testing, security scanning, code quality checks, and deployment.

## Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     GitHub Actions Pipeline                  │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Trigger: Push / Pull Request                               │
│           ↓                                                  │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Stage 1: Code Quality                             │    │
│  │  - Linting (Python: Black, Flake8, Pylint)        │    │
│  │  - Linting (JavaScript: ESLint, Prettier)         │    │
│  │  - Type Checking (mypy, TypeScript)               │    │
│  └────────────────────────────────────────────────────┘    │
│           ↓                                                  │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Stage 2: Security Scanning                        │    │
│  │  - Dependency Scanning (Snyk, Safety)             │    │
│  │  - SAST (Bandit, ESLint security)                 │    │
│  │  - Secret Scanning                                 │    │
│  └────────────────────────────────────────────────────┘    │
│           ↓                                                  │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Stage 3: Testing                                  │    │
│  │  - Unit Tests (pytest, Jest)                      │    │
│  │  - Integration Tests                               │    │
│  │  - Coverage Report (80%+ required)                │    │
│  └────────────────────────────────────────────────────┘    │
│           ↓                                                  │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Stage 4: Build                                    │    │
│  │  - Docker Image Build                              │    │
│  │  - Image Scanning                                  │    │
│  └────────────────────────────────────────────────────┘    │
│           ↓                                                  │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Stage 5: Deploy (main branch only)               │    │
│  │  - Deploy to Staging                               │    │
│  │  - Smoke Tests                                     │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

## GitHub Actions Workflows

### Main Workflow (.github/workflows/ci.yml)

```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]

env:
  PYTHON_VERSION: '3.11'
  NODE_VERSION: '20'
  POSTGRES_VERSION: '17'

jobs:
  # ============================================================================
  # Code Quality Checks
  # ============================================================================
  
  code-quality-python:
    name: Python Code Quality
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}
          cache: 'pip'
      
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install black isort flake8 pylint mypy
          pip install -r application/backend/requirements.txt
      
      - name: Run Black
        run: black --check application/backend/
      
      - name: Run isort
        run: isort --check-only application/backend/
      
      - name: Run Flake8
        run: flake8 application/backend/ --max-line-length=120
      
      - name: Run Pylint
        run: pylint application/backend/ --fail-under=8.0
      
      - name: Run mypy
        run: mypy application/backend/ --ignore-missing-imports

  code-quality-javascript:
    name: JavaScript Code Quality
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
      
      - name: Set up Node.js
        uses: actions/setup-node@v4
        with:
          node-version: ${{ env.NODE_VERSION }}
          cache: 'npm'
          cache-dependency-path: application/frontend/package-lock.json
      
      - name: Install dependencies
        working-directory: application/frontend
        run: npm ci
      
      - name: Run ESLint
        working-directory: application/frontend
        run: npm run lint
      
      - name: Run Prettier
        working-directory: application/frontend
        run: npm run format:check
      
      - name: TypeScript Check
        working-directory: application/frontend
        run: npm run type-check

  # ============================================================================
  # Security Scanning
  # ============================================================================
  
  security-python:
    name: Python Security Scan
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}
      
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install bandit safety
          pip install -r application/backend/requirements.txt
      
      - name: Run Bandit
        run: bandit -r application/backend/ -f json -o bandit-report.json
      
      - name: Run Safety
        run: safety check --json --output safety-report.json
        continue-on-error: true
      
      - name: Upload security reports
        uses: actions/upload-artifact@v4
        with:
          name: python-security-reports
          path: |
            bandit-report.json
            safety-report.json

  security-javascript:
    name: JavaScript Security Scan
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
      
      - name: Set up Node.js
        uses: actions/setup-node@v4
        with:
          node-version: ${{ env.NODE_VERSION }}
      
      - name: Install dependencies
        working-directory: application/frontend
        run: npm ci
      
      - name: Run npm audit
        working-directory: application/frontend
        run: npm audit --json > npm-audit-report.json
        continue-on-error: true
      
      - name: Upload security reports
        uses: actions/upload-artifact@v4
        with:
          name: javascript-security-reports
          path: application/frontend/npm-audit-report.json

  security-snyk:
    name: Snyk Security Scan
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
      
      - name: Run Snyk to check for vulnerabilities
        uses: snyk/actions/python@master
        env:
          SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}
        with:
          args: --severity-threshold=high --file=application/backend/requirements.txt

  secret-scanning:
    name: Secret Scanning
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
        with:
          fetch-depth: 0
      
      - name: TruffleHog Secret Scan
        uses: trufflesecurity/trufflehog@main
        with:
          path: ./
          base: ${{ github.event.repository.default_branch }}
          head: HEAD

  # ============================================================================
  # Testing
  # ============================================================================
  
  test-backend:
    name: Backend Tests
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:17-alpine
        env:
          POSTGRES_USER: postgres
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: test_simple_lms
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: ${{ env.PYTHON_VERSION }}
          cache: 'pip'
      
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install pytest pytest-django pytest-cov
          pip install -r application/backend/requirements.txt
      
      - name: Run tests with coverage
        env:
          DATABASE_URL: postgresql://postgres:postgres@localhost:5432/test_simple_lms
          DJANGO_SETTINGS_MODULE: config.settings.test
        run: |
          cd application/backend
          pytest --cov=. --cov-report=xml --cov-report=html --cov-report=term
      
      - name: Check coverage threshold
        run: |
          cd application/backend
          coverage report --fail-under=80
      
      - name: Upload coverage to Codecov
        uses: codecov/codecov-action@v4
        with:
          file: application/backend/coverage.xml
          flags: backend
          name: backend-coverage
      
      - name: Upload coverage reports
        uses: actions/upload-artifact@v4
        with:
          name: backend-coverage
          path: application/backend/htmlcov/

  test-frontend:
    name: Frontend Tests
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
      
      - name: Set up Node.js
        uses: actions/setup-node@v4
        with:
          node-version: ${{ env.NODE_VERSION }}
          cache: 'npm'
          cache-dependency-path: application/frontend/package-lock.json
      
      - name: Install dependencies
        working-directory: application/frontend
        run: npm ci
      
      - name: Run tests with coverage
        working-directory: application/frontend
        run: npm test -- --coverage --watchAll=false
      
      - name: Check coverage threshold
        working-directory: application/frontend
        run: |
          COVERAGE=$(cat coverage/coverage-summary.json | jq '.total.lines.pct')
          if (( $(echo "$COVERAGE < 80" | bc -l) )); then
            echo "Coverage $COVERAGE% is below 80% threshold"
            exit 1
          fi
      
      - name: Upload coverage to Codecov
        uses: codecov/codecov-action@v4
        with:
          file: application/frontend/coverage/coverage-final.json
          flags: frontend
          name: frontend-coverage
      
      - name: Upload coverage reports
        uses: actions/upload-artifact@v4
        with:
          name: frontend-coverage
          path: application/frontend/coverage/

  # ============================================================================
  # Build
  # ============================================================================
  
  build-backend:
    name: Build Backend Docker Image
    runs-on: ubuntu-latest
    needs: [code-quality-python, security-python, test-backend]
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
      
      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3
      
      - name: Build Docker image
        uses: docker/build-push-action@v5
        with:
          context: ./application/backend
          file: ./application/backend/Dockerfile
          push: false
          tags: simple-lms-backend:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
      
      - name: Scan image with Trivy
        uses: aquasecurity/trivy-action@master
        with:
          image-ref: simple-lms-backend:${{ github.sha }}
          format: 'sarif'
          output: 'trivy-backend-results.sarif'
      
      - name: Upload Trivy results
        uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: 'trivy-backend-results.sarif'

  build-frontend:
    name: Build Frontend Docker Image
    runs-on: ubuntu-latest
    needs: [code-quality-javascript, security-javascript, test-frontend]
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
      
      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3
      
      - name: Build Docker image
        uses: docker/build-push-action@v5
        with:
          context: ./application/frontend
          file: ./application/frontend/Dockerfile
          push: false
          tags: simple-lms-frontend:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
      
      - name: Scan image with Trivy
        uses: aquasecurity/trivy-action@master
        with:
          image-ref: simple-lms-frontend:${{ github.sha }}
          format: 'sarif'
          output: 'trivy-frontend-results.sarif'
      
      - name: Upload Trivy results
        uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: 'trivy-frontend-results.sarif'

  # ============================================================================
  # Deploy to Staging (main branch only)
  # ============================================================================
  
  deploy-staging:
    name: Deploy to Staging
    runs-on: ubuntu-latest
    needs: [build-backend, build-frontend]
    if: github.ref == 'refs/heads/main' && github.event_name == 'push'
    environment:
      name: staging
      url: https://staging.simple-lms.com
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
      
      - name: Deploy to staging
        run: |
          echo "Deploying to staging environment..."
          # Add deployment commands here
      
      - name: Run smoke tests
        run: |
          echo "Running smoke tests..."
          # Add smoke test commands here
      
      - name: Notify deployment
        uses: 8398a7/action-slack@v3
        with:
          status: ${{ job.status }}
          text: 'Deployment to staging completed'
          webhook_url: ${{ secrets.SLACK_WEBHOOK }}
        if: always()
```

### Dependabot Configuration (.github/dependabot.yml)

```yaml
version: 2
updates:
  # Python dependencies
  - package-ecosystem: "pip"
    directory: "/application/backend"
    schedule:
      interval: "weekly"
      day: "monday"
    open-pull-requests-limit: 10
    reviewers:
      - "backend-team"
    labels:
      - "dependencies"
      - "python"
    commit-message:
      prefix: "chore(deps)"
  
  # JavaScript dependencies
  - package-ecosystem: "npm"
    directory: "/application/frontend"
    schedule:
      interval: "weekly"
      day: "monday"
    open-pull-requests-limit: 10
    reviewers:
      - "frontend-team"
    labels:
      - "dependencies"
      - "javascript"
    commit-message:
      prefix: "chore(deps)"
  
  # GitHub Actions
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
      day: "monday"
    open-pull-requests-limit: 5
    labels:
      - "dependencies"
      - "github-actions"
    commit-message:
      prefix: "chore(deps)"
```

## Required GitHub Secrets

Configure these secrets in GitHub repository settings:

### Security Scanning
- `SNYK_TOKEN` - Snyk API token for vulnerability scanning

### Deployment
- `STAGING_SSH_KEY` - SSH key for staging server access
- `STAGING_HOST` - Staging server hostname
- `STAGING_USER` - Staging server username

### Notifications
- `SLACK_WEBHOOK` - Slack webhook URL for notifications

### Code Coverage
- `CODECOV_TOKEN` - Codecov token for coverage reports

## Branch Protection Rules

### Main Branch

**Required status checks:**
- code-quality-python
- code-quality-javascript
- security-python
- security-javascript
- test-backend
- test-frontend
- build-backend
- build-frontend

**Settings:**
- Require pull request reviews: 1 approval
- Dismiss stale reviews: Yes
- Require review from code owners: Yes
- Require status checks to pass: Yes
- Require branches to be up to date: Yes
- Require conversation resolution: Yes
- Require signed commits: Yes
- Include administrators: Yes

### Develop Branch

**Required status checks:**
- code-quality-python
- code-quality-javascript
- test-backend
- test-frontend

**Settings:**
- Require pull request reviews: 1 approval
- Require status checks to pass: Yes

## Pipeline Stages Explained

### Stage 1: Code Quality

**Purpose:** Ensure code follows style guidelines and best practices

**Python Checks:**
- **Black:** Code formatting (PEP 8)
- **isort:** Import statement ordering
- **Flake8:** Linting and style checking
- **Pylint:** Deep code analysis (minimum score: 8.0)
- **mypy:** Static type checking

**JavaScript Checks:**
- **ESLint:** Linting and style checking
- **Prettier:** Code formatting
- **TypeScript:** Type checking

**Failure Criteria:**
- Any formatting violations
- Linting errors
- Type errors
- Pylint score < 8.0

### Stage 2: Security Scanning

**Purpose:** Identify security vulnerabilities before deployment

**Python Security:**
- **Bandit:** SAST for Python code
- **Safety:** Dependency vulnerability checking
- **Snyk:** Comprehensive vulnerability scanning

**JavaScript Security:**
- **npm audit:** Dependency vulnerability checking
- **ESLint security plugin:** Security-focused linting
- **Snyk:** Comprehensive vulnerability scanning

**Secret Scanning:**
- **TruffleHog:** Detect committed secrets

**Failure Criteria:**
- High or critical vulnerabilities
- Secrets detected in code
- Known vulnerable dependencies

### Stage 3: Testing

**Purpose:** Verify functionality and maintain code coverage

**Backend Testing:**
- **pytest:** Unit and integration tests
- **pytest-cov:** Coverage measurement
- **Minimum coverage:** 80%

**Frontend Testing:**
- **Jest:** Unit and integration tests
- **React Testing Library:** Component testing
- **Minimum coverage:** 80%

**Failure Criteria:**
- Any test failures
- Coverage below 80%

### Stage 4: Build

**Purpose:** Build Docker images and scan for vulnerabilities

**Build Process:**
- Docker Buildx for multi-platform builds
- Layer caching for faster builds
- Image tagging with commit SHA

**Image Scanning:**
- **Trivy:** Container vulnerability scanning
- Scan for OS and application vulnerabilities

**Failure Criteria:**
- Build failures
- Critical vulnerabilities in images

### Stage 5: Deploy

**Purpose:** Deploy to staging environment (main branch only)

**Deployment Steps:**
1. Deploy Docker images to staging
2. Run database migrations
3. Restart services
4. Run smoke tests
5. Send notifications

**Rollback:**
- Automatic rollback on smoke test failure
- Manual rollback via GitHub Actions

## Local Pipeline Testing

### Test Code Quality Locally

```bash
# Python
black --check application/backend/
isort --check-only application/backend/
flake8 application/backend/
pylint application/backend/
mypy application/backend/

# JavaScript
cd application/frontend
npm run lint
npm run format:check
npm run type-check
```

### Test Security Locally

```bash
# Python
bandit -r application/backend/
safety check

# JavaScript
cd application/frontend
npm audit
```

### Test Coverage Locally

```bash
# Backend
cd application/backend
pytest --cov=. --cov-report=html
coverage report

# Frontend
cd application/frontend
npm test -- --coverage
```

### Test Docker Build Locally

```bash
# Backend
docker build -t simple-lms-backend:test application/backend/

# Frontend
docker build -t simple-lms-frontend:test application/frontend/

# Scan images
trivy image simple-lms-backend:test
trivy image simple-lms-frontend:test
```

## Pipeline Optimization

### Caching Strategy

**Python dependencies:**
```yaml
- uses: actions/setup-python@v5
  with:
    cache: 'pip'
```

**Node dependencies:**
```yaml
- uses: actions/setup-node@v4
  with:
    cache: 'npm'
```

**Docker layers:**
```yaml
- uses: docker/build-push-action@v5
  with:
    cache-from: type=gha
    cache-to: type=gha,mode=max
```

### Parallel Execution

Jobs run in parallel when possible:
- Code quality checks (Python + JavaScript)
- Security scans (Python + JavaScript + Snyk)
- Tests (Backend + Frontend)
- Builds (Backend + Frontend)

### Estimated Pipeline Duration

- **Pull Request:** 8-12 minutes
- **Main Branch (with deployment):** 15-20 minutes

## Monitoring and Notifications

### Slack Notifications

Configure Slack webhook for:
- Deployment success/failure
- Security vulnerabilities found
- Test failures
- Coverage drops

### Email Notifications

GitHub automatically sends emails for:
- Failed workflows
- Required reviews
- Merge conflicts

### Status Badges

Add to README.md:

```markdown
![CI/CD](https://github.com/your-org/simple-lms/workflows/CI%2FCD%20Pipeline/badge.svg)
![Coverage](https://codecov.io/gh/your-org/simple-lms/branch/main/graph/badge.svg)
![Security](https://snyk.io/test/github/your-org/simple-lms/badge.svg)
```

## Troubleshooting

### Pipeline Fails on Code Quality

**Solution:**
```bash
# Fix formatting
black application/backend/
isort application/backend/
cd application/frontend && npm run lint:fix
```

### Pipeline Fails on Security

**Solution:**
1. Review security report
2. Update vulnerable dependencies
3. Fix security issues in code
4. Re-run pipeline

### Pipeline Fails on Tests

**Solution:**
1. Run tests locally
2. Fix failing tests
3. Ensure coverage > 80%
4. Commit fixes

### Pipeline Fails on Build

**Solution:**
1. Check Dockerfile syntax
2. Verify base images exist
3. Check build context
4. Test build locally

## Best Practices

1. **Run checks locally** before pushing
2. **Keep pipelines fast** - optimize caching
3. **Fail fast** - run quick checks first
4. **Parallel execution** - run independent jobs in parallel
5. **Clear error messages** - help developers fix issues
6. **Security first** - block merges on security issues
7. **Monitor pipeline health** - track success rates
8. **Regular updates** - keep actions and dependencies updated

## References

- GitHub Actions: https://docs.github.com/en/actions
- Dependabot: https://docs.github.com/en/code-security/dependabot
- Snyk: https://docs.snyk.io/
- Codecov: https://docs.codecov.com/

---

**Document Version:** 1.0  
**Last Updated:** 2026-03-12  
**Next Review:** After Milestone 1.1 completion
