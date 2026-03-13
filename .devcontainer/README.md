# Simple LMS Development Container

This directory contains the VS Code Dev Container configuration for Simple LMS, providing a consistent, reproducible development environment.

## What's Included

### Development Tools

**Python (3.11+)**
- Django 6.2.x support
- Code formatters: Black, isort
- Linters: Flake8, Pylint, mypy
- Testing: pytest, pytest-django, pytest-cov
- Security: Bandit, Safety
- Debugging: ipdb, ipython
- Django tools: django-debug-toolbar, django-extensions

**Node.js (20.x LTS)**
- React 19.x support
- Package managers: npm, yarn
- TypeScript support
- Linters: ESLint, Prettier
- Testing tools ready

**Database**
- PostgreSQL 17.x client
- psql command-line tool
- Database extensions: uuid-ossp, pgcrypto

**Additional Tools**
- Git with helpful aliases
- Docker-in-Docker support
- HTTPie for API testing
- Vim, nano editors
- Network utilities

### VS Code Extensions

The container automatically installs:
- Python development (Pylance, Black, isort, Flake8, mypy)
- Django support
- JavaScript/TypeScript/React tools
- Docker tools
- GitLens for Git visualization
- Database tools (SQLTools)
- API testing (REST Client, Thunder Client)
- Security scanning (Snyk)
- Accessibility linting (axe)
- Markdown tools
- And more...

## Getting Started

### Prerequisites

1. **Install VS Code**: https://code.visualstudio.com/
2. **Install Docker Desktop**: https://www.docker.com/products/docker-desktop
3. **Install Dev Containers extension**: 
   - Open VS Code
   - Go to Extensions (Ctrl+Shift+X / Cmd+Shift+X)
   - Search for "Dev Containers"
   - Install the extension by Microsoft

### Opening the Project

**Method 1: Command Palette**
1. Open VS Code
2. Press `F1` or `Ctrl+Shift+P` (Cmd+Shift+P on macOS)
3. Type "Dev Containers: Open Folder in Container"
4. Select the `simple-lms` folder
5. Wait for the container to build (first time takes 5-10 minutes)

**Method 2: Notification**
1. Open the `simple-lms` folder in VS Code
2. Click "Reopen in Container" when prompted
3. Wait for the container to build

**Method 3: Remote Explorer**
1. Click the Remote Explorer icon in the sidebar
2. Find your folder under "Dev Containers"
3. Click the folder icon to open

### First Time Setup

After the container starts for the first time:

1. **Generate secure secrets** (IMPORTANT):
   ```bash
   # Quick setup (recommended)
   cd local-scripts/secret-gen
   ./setup.sh
   
   # Or manually
   python local-scripts/secret-gen/generate_secrets.py
   ```

2. **Verify .env file**:
   ```bash
   # Check that secrets were generated
   python local-scripts/secret-gen/validate_secrets.py
   ```

3. **Install Python dependencies** (if not already done):
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Node dependencies** (if frontend exists):
   ```bash
   cd application/frontend
   npm install
   ```

5. **Run database migrations**:
   ```bash
   manage migrate
   ```

6. **Create a superuser**:
   ```bash
   manage createsuperuser
   ```

## Daily Development Workflow

### Starting Development

The container starts automatically when you open the project. PostgreSQL is ready when you see:
```
✓ PostgreSQL is ready
```

### Running the Application

**Backend (Django)**:
```bash
manage runserver 0.0.0.0:8000
```
Access at: http://localhost:8000

**Frontend (React)**:
```bash
cd application/frontend
npm start
```
Access at: http://localhost:3000

### Running Tests

**Backend tests**:
```bash
test-backend                    # Run all backend tests
pytest application/backend/tests -v  # Verbose output
pytest --cov                    # With coverage report
```

**Frontend tests**:
```bash
test-frontend                   # Run all frontend tests
cd application/frontend && npm test -- --coverage  # With coverage
```

### Code Quality

**Python**:
```bash
lint-python                     # Format and lint all Python code
black application/backend/      # Format only
isort application/backend/      # Sort imports only
flake8 application/backend/     # Lint only
pylint application/backend/     # Deep analysis
mypy application/backend/       # Type checking
```

**JavaScript**:
```bash
lint-js                         # Lint JavaScript/React code
cd application/frontend && npm run lint:fix  # Auto-fix issues
```

**Security**:
```bash
security-check                  # Run security scans
bandit -r application/backend/  # Python security
safety check                    # Check dependencies
```

### Database Management

**Connect to database**:
```bash
psql -h localhost -U postgres -d simple_lms
```

**Run migrations**:
```bash
manage makemigrations           # Create migrations
manage migrate                  # Apply migrations
manage showmigrations           # Show migration status
```

**Database shell**:
```bash
manage dbshell                  # PostgreSQL shell
manage shell                    # Django shell
manage shell_plus               # Enhanced Django shell (django-extensions)
```

### Useful Aliases

The container includes these helpful aliases:

- `ll` - List files with details
- `dc` - docker-compose
- `dcu` - docker-compose up
- `dcd` - docker-compose down
- `manage` - Django manage.py shortcut
- `test-backend` - Run backend tests
- `test-frontend` - Run frontend tests
- `lint-python` - Format and lint Python
- `lint-js` - Lint JavaScript
- `security-check` - Run security scans

## Container Features

### Persistent Data

The following data persists between container rebuilds:
- PostgreSQL database (in Docker volume)
- Bash history
- Python packages (in virtual environment)
- Node modules

### Port Forwarding

These ports are automatically forwarded:
- `8000` - Django backend
- `3000` - React frontend
- `5432` - PostgreSQL
- `80` - NGINX HTTP
- `443` - NGINX HTTPS

### Environment Variables

Environment variables are loaded from the `.env` file in the project root:

**Configuration priority:**
1. `.env` file (loaded by docker-compose)
2. Environment variables in `docker-compose.yml` (can override .env)
3. Environment variables in `devcontainer.json` (can override both)

**Required secrets:**
- `DJANGO_SECRET_KEY` - Django cryptographic signing
- `ENCRYPTION_KEY` - Field-level encryption (Fernet)
- `JWT_SECRET_KEY` - JWT token signing

**Generate secrets:**
```bash
python local-scripts/secret-gen/generate_secrets.py
```

**Validate secrets:**
```bash
python local-scripts/secret-gen/validate_secrets.py
```

**Note:** The devcontainer automatically loads `.env` on startup. If you update `.env`, rebuild the container:
```bash
# In VS Code: F1 → Dev Containers: Rebuild Container
```

## Troubleshooting

### Container won't start

1. **Check Docker is running**:
   ```bash
   docker ps
   ```

2. **Rebuild container**:
   - Press `F1`
   - Type "Dev Containers: Rebuild Container"
   - Select and wait

3. **Check logs**:
   - View → Output
   - Select "Dev Containers" from dropdown

### PostgreSQL connection issues

1. **Check PostgreSQL is running**:
   ```bash
   pg_isready -h localhost -p 5432 -U postgres
   ```

2. **Restart PostgreSQL**:
   ```bash
   docker-compose restart postgres
   ```

3. **Check logs**:
   ```bash
   docker-compose logs postgres
   ```

### Python packages not found

1. **Activate virtual environment**:
   ```bash
   source .venv/bin/activate
   ```

2. **Reinstall packages**:
   ```bash
   pip install -r requirements.txt
   ```

### Node modules issues

1. **Clear cache and reinstall**:
   ```bash
   cd application/frontend
   rm -rf node_modules package-lock.json
   npm install
   ```

### Permission issues

The container runs as the `vscode` user. If you encounter permission issues:

1. **Check file ownership**:
   ```bash
   ls -la
   ```

2. **Fix ownership** (if needed):
   ```bash
   sudo chown -R vscode:vscode /workspace
   ```

## Customization

### Adding VS Code Extensions

Edit `.devcontainer/devcontainer.json`:
```json
"extensions": [
  "existing.extension",
  "your.new-extension"
]
```

### Adding System Packages

Edit `.devcontainer/Dockerfile`:
```dockerfile
RUN apt-get update \
    && apt-get -y install --no-install-recommends \
    your-package-name
```

### Adding Python Packages

Edit `.devcontainer/Dockerfile` or add to `requirements.txt`:
```dockerfile
RUN pip install --no-cache-dir \
    your-python-package
```

### Modifying Database Configuration

Edit `.devcontainer/docker-compose.yml`:
```yaml
postgres:
  environment:
    POSTGRES_DB: your_db_name
```

## Best Practices

1. **Commit often**: The container includes Git with helpful aliases
2. **Run tests**: Use pre-commit hooks to ensure code quality
3. **Check security**: Run `security-check` regularly
4. **Keep dependencies updated**: Review and update regularly
5. **Use virtual environment**: Always activate `.venv`
6. **Follow conventions**: Use provided linters and formatters
7. **Document changes**: Update docs as you develop

## Resources

- **Project Documentation**: `docs/`
- **Project Plan**: `docs/planning/project_plan/`
- **Recommended Tools**: `docs/planning/project_plan/recommended-tools.md`
- **Workflow Guide**: `docs/planning/project_plan/workflow.md`
- **Phase 1 Plan**: `docs/planning/project_plan/phases/phase-1-foundation/`

## Support

For issues or questions:
1. Check this README
2. Review project documentation
3. Check container logs
4. Rebuild container if needed
5. Consult recommended-tools.md for tool-specific help

---

**Happy Coding! 🚀**
