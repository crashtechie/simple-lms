# Recommended Tools

This document lists recommended tools and software for developing Simple LMS. These tools support the security-first, test-driven development approach and help maintain code quality, compliance, and productivity.

## Required Tools

### Core Development

**Docker Desktop**
- Version: 29.x.x or later
- Purpose: Container orchestration for local development
- Installation: https://www.docker.com/products/docker-desktop
- Why: Ensures consistent development environment across all machines

**Docker Compose**
- Version: 5.x.x or later
- Purpose: Multi-container application management
- Installation: Included with Docker Desktop
- Why: Simplifies running PostgreSQL, Django, React, and NGINX together

**Git**
- Version: 2.40+ recommended
- Purpose: Version control
- Installation: https://git-scm.com/downloads
- Why: Required for code management and GitHub integration

**Python**
- Version: 3.11 or later
- Purpose: Backend development (Django)
- Installation: https://www.python.org/downloads/
- Why: Django 6.2.x requires Python 3.11+

**Node.js**
- Version: 20.x LTS or later
- Purpose: Frontend development (React)
- Installation: https://nodejs.org/
- Why: Required for React 19.x and build tools

**PostgreSQL Client**
- Version: 17.x
- Purpose: Database management and debugging
- Installation: https://www.postgresql.org/download/
- Why: Direct database access for troubleshooting

---

## Development Environment

### Code Editors

**Visual Studio Code** (Recommended)
- Purpose: Primary code editor
- Installation: https://code.visualstudio.com/
- Extensions:
  - Python (Microsoft)
  - Pylance (Microsoft)
  - Django (Baptiste Darthenay)
  - ESLint (Microsoft)
  - Prettier (Prettier)
  - Docker (Microsoft)
  - GitLens (GitKraken)
  - REST Client (Huachao Mao)
  - Thunder Client (Thunder Client)
  - YAML (Red Hat)
  - Markdown All in One (Yu Zhang)

**PyCharm Professional** (Alternative)
- Purpose: Python/Django-focused IDE
- Installation: https://www.jetbrains.com/pycharm/
- Why: Excellent Django support, database tools, debugging
- Note: Free for students and open-source projects

**Cursor** (Alternative)
- Purpose: AI-powered code editor
- Installation: https://cursor.sh/
- Why: Built-in AI assistance for coding

---

## Python Development

### Package Management

**pip**
- Purpose: Python package installer
- Installation: Included with Python
- Usage: `pip install -r requirements.txt`

**virtualenv / venv**
- Purpose: Python virtual environments
- Installation: `pip install virtualenv`
- Usage: `python -m venv venv`
- Why: Isolate project dependencies

**Poetry** (Alternative)
- Purpose: Modern Python dependency management
- Installation: https://python-poetry.org/docs/#installation
- Why: Better dependency resolution, lock files

### Code Quality

**Black**
- Purpose: Python code formatter
- Installation: `pip install black`
- Usage: `black .`
- Why: Consistent code style, PEP 8 compliant

**isort**
- Purpose: Import statement organizer
- Installation: `pip install isort`
- Usage: `isort .`
- Why: Consistent import ordering

**Flake8**
- Purpose: Python linter
- Installation: `pip install flake8`
- Usage: `flake8 .`
- Why: Catch style issues and potential bugs

**mypy**
- Purpose: Static type checker
- Installation: `pip install mypy`
- Usage: `mypy .`
- Why: Type safety, catch type-related bugs early

**pylint**
- Purpose: Comprehensive Python linter
- Installation: `pip install pylint`
- Usage: `pylint application/backend/`
- Why: Deep code analysis, best practices enforcement

### Testing

**pytest**
- Purpose: Testing framework
- Installation: `pip install pytest`
- Usage: `pytest`
- Why: More powerful than unittest, better fixtures

**pytest-django**
- Purpose: Django testing utilities
- Installation: `pip install pytest-django`
- Why: Simplifies Django testing with pytest

**pytest-cov**
- Purpose: Code coverage reporting
- Installation: `pip install pytest-cov`
- Usage: `pytest --cov=. --cov-report=html`
- Why: Track test coverage, ensure 80%+ target

**factory_boy**
- Purpose: Test data generation
- Installation: `pip install factory_boy`
- Why: Create test fixtures easily

**Faker**
- Purpose: Fake data generation
- Installation: `pip install faker`
- Why: Generate realistic test data

---

## JavaScript/React Development

### Package Management

**npm**
- Purpose: Node package manager
- Installation: Included with Node.js
- Usage: `npm install`

**yarn** (Alternative)
- Purpose: Fast, reliable package manager
- Installation: `npm install -g yarn`
- Why: Faster installs, better dependency resolution

### Code Quality

**ESLint**
- Purpose: JavaScript/TypeScript linter
- Installation: `npm install --save-dev eslint`
- Configuration: `.eslintrc.js`
- Why: Catch JavaScript errors and enforce style

**Prettier**
- Purpose: Code formatter
- Installation: `npm install --save-dev prettier`
- Configuration: `.prettierrc`
- Why: Consistent code formatting

**TypeScript**
- Purpose: Type-safe JavaScript
- Installation: `npm install --save-dev typescript`
- Why: Type safety, better IDE support, fewer runtime errors

### Testing

**Vitest**
- Purpose: Fast unit testing framework
- Installation: `npm install --save-dev vitest`
- Why: Fast, Vite-native, modern testing

**React Testing Library**
- Purpose: React component testing
- Installation: `npm install --save-dev @testing-library/react`
- Why: Test components like users interact with them

**Cypress**
- Purpose: End-to-end testing
- Installation: `npm install --save-dev cypress`
- Why: Reliable E2E tests, great debugging

**Playwright** (Alternative)
- Purpose: End-to-end testing
- Installation: `npm install --save-dev @playwright/test`
- Why: Multi-browser support, fast, reliable

---

## Database Tools

**pgAdmin**
- Purpose: PostgreSQL GUI
- Installation: https://www.pgadmin.org/download/
- Why: Visual database management, query builder

**DBeaver** (Alternative)
- Purpose: Universal database tool
- Installation: https://dbeaver.io/download/
- Why: Supports multiple databases, free, powerful

**TablePlus** (Alternative, macOS/Windows)
- Purpose: Modern database GUI
- Installation: https://tableplus.com/
- Why: Clean interface, fast, supports multiple databases

**psql**
- Purpose: PostgreSQL command-line client
- Installation: Included with PostgreSQL
- Usage: `psql -U postgres -d simple_lms`
- Why: Quick database access, scripting

---

## API Development & Testing

**Postman**
- Purpose: API testing and documentation
- Installation: https://www.postman.com/downloads/
- Why: Test APIs, create collections, generate documentation

**Insomnia** (Alternative)
- Purpose: API client
- Installation: https://insomnia.rest/download
- Why: Clean interface, GraphQL support

**HTTPie**
- Purpose: Command-line HTTP client
- Installation: `pip install httpie`
- Usage: `http GET localhost:8000/api/v1/users/`
- Why: Human-friendly curl alternative

**Swagger UI**
- Purpose: API documentation
- Installation: Integrated with Django REST Framework
- Why: Interactive API documentation, OpenAPI standard

---

## Security Tools

**Snyk**
- Purpose: Dependency vulnerability scanning
- Installation: https://snyk.io/
- Integration: GitHub Actions
- Why: Catch vulnerable dependencies early

**Bandit**
- Purpose: Python security linter
- Installation: `pip install bandit`
- Usage: `bandit -r application/backend/`
- Why: Find common security issues in Python code

**Safety**
- Purpose: Python dependency security checker
- Installation: `pip install safety`
- Usage: `safety check`
- Why: Check for known security vulnerabilities

**npm audit**
- Purpose: Node.js dependency security checker
- Installation: Built into npm
- Usage: `npm audit`
- Why: Find vulnerabilities in npm packages

**OWASP ZAP**
- Purpose: Web application security scanner
- Installation: https://www.zaproxy.org/download/
- Why: Find security vulnerabilities in running application

**SonarQube** (Optional)
- Purpose: Continuous code quality inspection
- Installation: https://www.sonarqube.org/downloads/
- Why: Comprehensive code quality and security analysis

---

## Git & Version Control

**GitHub Desktop** (Optional)
- Purpose: Git GUI
- Installation: https://desktop.github.com/
- Why: Visual git operations, easier for beginners

**GitKraken** (Alternative)
- Purpose: Git GUI
- Installation: https://www.gitkraken.com/
- Why: Powerful visualization, merge conflict resolution

**Conventional Commits CLI**
- Purpose: Enforce commit message format
- Installation: `npm install -g @commitlint/cli @commitlint/config-conventional`
- Why: Consistent commit messages, automated changelogs

**Husky**
- Purpose: Git hooks
- Installation: `npm install --save-dev husky`
- Why: Run tests/linting before commits

---

## Documentation

**Markdown Editors**

**Typora** (Recommended)
- Purpose: WYSIWYG Markdown editor
- Installation: https://typora.io/
- Why: Clean interface, live preview

**MarkText** (Free Alternative)
- Purpose: Markdown editor
- Installation: https://github.com/marktext/marktext
- Why: Free, open-source, similar to Typora

**Diagram Tools**

**draw.io / diagrams.net**
- Purpose: Diagram creation
- Installation: https://www.diagrams.net/
- Why: Free, powerful, integrates with GitHub

**Mermaid**
- Purpose: Diagram as code
- Installation: Integrated in many tools
- Why: Version-controlled diagrams, easy to maintain

**Excalidraw**
- Purpose: Hand-drawn style diagrams
- Installation: https://excalidraw.com/
- Why: Quick sketches, collaborative

---

## Monitoring & Debugging

**Django Debug Toolbar**
- Purpose: Django debugging
- Installation: `pip install django-debug-toolbar`
- Why: SQL query analysis, performance profiling

**React Developer Tools**
- Purpose: React debugging
- Installation: Browser extension
- Why: Inspect React component tree, props, state

**Redux DevTools** (If using Redux)
- Purpose: Redux state debugging
- Installation: Browser extension
- Why: Time-travel debugging, state inspection

**Sentry** (Optional)
- Purpose: Error tracking and monitoring
- Installation: https://sentry.io/
- Why: Real-time error tracking, performance monitoring

---

## Collaboration & Project Management

**GitHub Projects**
- Purpose: Project management
- Installation: Built into GitHub
- Why: Integrated with repository, Kanban boards

**Slack** (Optional)
- Purpose: Team communication
- Installation: https://slack.com/downloads
- Why: Real-time communication, integrations

**Discord** (Alternative)
- Purpose: Team communication
- Installation: https://discord.com/download
- Why: Free, voice channels, screen sharing

---

## Accessibility Testing

**axe DevTools**
- Purpose: Accessibility testing
- Installation: Browser extension
- Why: WCAG 2.2 compliance checking

**WAVE**
- Purpose: Web accessibility evaluation
- Installation: Browser extension or https://wave.webaim.org/
- Why: Visual accessibility feedback

**Lighthouse**
- Purpose: Performance and accessibility auditing
- Installation: Built into Chrome DevTools
- Why: Comprehensive audits, performance metrics

**NVDA** (Windows)
- Purpose: Screen reader testing
- Installation: https://www.nvaccess.org/download/
- Why: Test with actual screen reader

**VoiceOver** (macOS)
- Purpose: Screen reader testing
- Installation: Built into macOS
- Why: Test with actual screen reader

---

## Performance Testing

**Locust**
- Purpose: Load testing
- Installation: `pip install locust`
- Why: Python-based, scalable load testing

**k6** (Alternative)
- Purpose: Load testing
- Installation: https://k6.io/docs/getting-started/installation/
- Why: Modern, developer-friendly load testing

**Apache JMeter** (Alternative)
- Purpose: Load testing
- Installation: https://jmeter.apache.org/download_jmeter.cgi
- Why: Comprehensive, GUI-based load testing

---

## Recommended VS Code Settings

Create `.vscode/settings.json` in project root:

```json
{
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "python.linting.flake8Enabled": true,
  "python.formatting.provider": "black",
  "python.testing.pytestEnabled": true,
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": true
  },
  "[python]": {
    "editor.defaultFormatter": "ms-python.black-formatter"
  },
  "[javascript]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  },
  "[typescript]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  },
  "[json]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  },
  "files.exclude": {
    "**/__pycache__": true,
    "**/*.pyc": true,
    "**/node_modules": true
  }
}
```

---

## Installation Quick Start

### macOS

```bash
# Install Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install core tools
brew install git python node postgresql docker

# Install Python tools
pip install black isort flake8 mypy pytest pytest-django pytest-cov

# Install Node tools
npm install -g yarn typescript eslint prettier
```

### Linux (Ubuntu/Debian)

```bash
# Update package list
sudo apt update

# Install core tools
sudo apt install git python3 python3-pip nodejs npm postgresql docker.io docker-compose

# Install Python tools
pip3 install black isort flake8 mypy pytest pytest-django pytest-cov

# Install Node tools
sudo npm install -g yarn typescript eslint prettier
```

### Windows

```powershell
# Install Chocolatey (package manager)
Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# Install core tools
choco install git python nodejs postgresql docker-desktop

# Install Python tools
pip install black isort flake8 mypy pytest pytest-django pytest-cov

# Install Node tools
npm install -g yarn typescript eslint prettier
```

---

## Tool Configuration Files

The project should include these configuration files:

- `.editorconfig` - Editor configuration
- `.gitignore` - Git ignore rules
- `.pylintrc` - Pylint configuration
- `pyproject.toml` - Python project configuration (Black, isort, mypy)
- `.flake8` - Flake8 configuration
- `pytest.ini` - Pytest configuration
- `.eslintrc.js` - ESLint configuration
- `.prettierrc` - Prettier configuration
- `tsconfig.json` - TypeScript configuration (if using TypeScript)
- `docker-compose.yml` - Docker services configuration
- `.github/workflows/` - GitHub Actions CI/CD

---

## Notes

- **Required tools** are essential for development
- **Recommended tools** significantly improve productivity
- **Alternative tools** are viable options based on preference
- **Optional tools** are nice-to-have for advanced workflows

Choose tools that fit your workflow, but ensure all required tools are installed for consistent development experience.

---

**Last Updated:** 2026-03-12
