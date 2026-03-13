# Infrastructure Setup - Complete Setup Guide

**Version:** 1.0  
**Last Updated:** 2026-03-12  
**Milestone:** 1.1 Infrastructure Setup

## Overview

This guide walks you through setting up the Simple LMS development environment from scratch. By the end, you'll have a fully functional local development environment with PostgreSQL, Django, React, and NGINX running in Docker containers.

**Estimated Time:** 30-45 minutes (first time)

## Prerequisites

### Required Software

1. **Docker Desktop**
   - Version: 29.x.x or later
   - Download: https://www.docker.com/products/docker-desktop
   - Verify: `docker --version`

2. **Docker Compose**
   - Version: 5.x.x or later
   - Included with Docker Desktop
   - Verify: `docker compose version`

3. **Git**
   - Version: 2.40+ recommended
   - Download: https://git-scm.com/downloads
   - Verify: `git --version`

4. **VS Code** (Recommended)
   - Download: https://code.visualstudio.com/
   - Install "Dev Containers" extension

### System Requirements

- **RAM:** 8GB minimum, 16GB recommended
- **Disk Space:** 10GB free space
- **OS:** macOS, Windows 10/11, or Linux
- **Network:** Internet connection for initial setup

## Step 1: Clone the Repository

```bash
# Clone the repository
git clone https://github.com/your-org/simple-lms.git

# Navigate to project directory
cd simple-lms

# Verify you're on the main branch
git branch
```

## Step 2: Environment Configuration

### Create Environment File

```bash
# Copy the example environment file
cp .env.example .env
```

### Edit Environment Variables

Open `.env` in your editor and update the following:

```bash
# Django Configuration
DJANGO_SECRET_KEY=your-unique-secret-key-here-change-this
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0

# Database Configuration
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/simple_lms
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=simple_lms
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

# Security (generate a secure key)
ENCRYPTION_KEY=generate-a-32-byte-key-here

# Development
DEVELOPMENT=True
NODE_ENV=development
```

**Important:** Generate a secure `DJANGO_SECRET_KEY`:

```bash
# Python method
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# Or use OpenSSL
openssl rand -base64 32
```

## Step 3: Using Dev Containers (Recommended)

### Option A: VS Code Dev Containers

1. **Open project in VS Code**:
   ```bash
   code .
   ```

2. **Reopen in Container**:
   - Click the notification "Reopen in Container"
   - Or press `F1` → "Dev Containers: Reopen in Container"

3. **Wait for build** (5-10 minutes first time):
   - Container builds automatically
   - Extensions install automatically
   - Dependencies install automatically

4. **Verify setup**:
   ```bash
   # Check Python
   python --version  # Should show 3.11+
   
   # Check Node
   node --version    # Should show 20.x
   
   # Check PostgreSQL
   pg_isready -h localhost -p 5432 -U postgres
   ```

5. **Skip to Step 5** (database setup)

### Option B: Manual Docker Setup

If not using Dev Containers, continue with Step 4.

## Step 4: Manual Docker Setup

### Build and Start Services

```bash
# Build Docker images
docker compose build

# Start all services
docker compose up -d

# Verify all services are running
docker compose ps
```

Expected output:
```
NAME                COMMAND                  SERVICE             STATUS              PORTS
simple-lms-backend  "python manage.py ru…"   backend             running             0.0.0.0:8000->8000/tcp
simple-lms-frontend "npm start"              frontend            running             0.0.0.0:3000->3000/tcp
simple-lms-postgres "docker-entrypoint.s…"   postgres            running             0.0.0.0:5432->5432/tcp
simple-lms-nginx    "nginx -g 'daemon of…"   nginx               running             0.0.0.0:80->80/tcp
```

### Check Service Logs

```bash
# View all logs
docker compose logs

# View specific service logs
docker compose logs backend
docker compose logs frontend
docker compose logs postgres

# Follow logs in real-time
docker compose logs -f
```

## Step 5: Database Setup

### Run Initial Migrations

```bash
# If using Dev Containers
manage migrate

# If using manual Docker setup
docker compose exec backend python manage.py migrate
```

Expected output:
```
Operations to perform:
  Apply all migrations: admin, auth, contenttypes, sessions
Running migrations:
  Applying contenttypes.0001_initial... OK
  Applying auth.0001_initial... OK
  ...
```

### Create Superuser

```bash
# If using Dev Containers
manage createsuperuser

# If using manual Docker setup
docker compose exec backend python manage.py createsuperuser
```

Follow the prompts:
```
Username: admin
Email address: admin@example.com
Password: ********
Password (again): ********
Superuser created successfully.
```

### Verify Database Connection

```bash
# Connect to PostgreSQL
psql -h localhost -U postgres -d simple_lms

# Or using Docker
docker compose exec postgres psql -U postgres -d simple_lms
```

In psql:
```sql
-- List tables
\dt

-- Check extensions
\dx

-- Exit
\q
```

## Step 6: Backend Setup (Django)

### Install Python Dependencies

```bash
# If using Dev Containers (already done automatically)
pip install -r requirements.txt

# If using manual Docker setup
docker compose exec backend pip install -r requirements.txt
```

### Verify Django Installation

```bash
# Check Django version
manage version

# Run Django checks
manage check

# Collect static files
manage collectstatic --noinput
```

### Test Django Admin

1. Start the backend (if not already running):
   ```bash
   manage runserver 0.0.0.0:8000
   ```

2. Open browser: http://localhost:8000/admin/

3. Login with superuser credentials

4. Verify you can access the admin interface

## Step 7: Frontend Setup (React)

### Install Node Dependencies

```bash
# Navigate to frontend directory
cd application/frontend

# Install dependencies
npm install

# Or using yarn
yarn install
```

### Start Development Server

```bash
# Start React dev server
npm start

# Or using yarn
yarn start
```

### Verify Frontend

1. Open browser: http://localhost:3000/

2. You should see the React welcome page

3. Check browser console for errors

## Step 8: Verify Complete Setup

### Check All Services

```bash
# Check service status
docker compose ps

# All services should show "running"
```

### Test Service Communication

```bash
# Test backend API
curl http://localhost:8000/admin/

# Test frontend
curl http://localhost:3000/

# Test database connection
psql -h localhost -U postgres -d simple_lms -c "SELECT version();"
```

### Run Test Suite

```bash
# Backend tests
test-backend

# Or manually
pytest application/backend/tests

# Frontend tests
test-frontend

# Or manually
cd application/frontend && npm test
```

## Step 9: Development Workflow

### Starting Development

```bash
# Start all services
docker compose up

# Or in detached mode
docker compose up -d

# View logs
docker compose logs -f
```

### Stopping Services

```bash
# Stop all services
docker compose down

# Stop and remove volumes (clean slate)
docker compose down -v
```

### Restarting Services

```bash
# Restart all services
docker compose restart

# Restart specific service
docker compose restart backend
```

## Step 10: Verify Installation Checklist

Use this checklist to ensure everything is working:

- [ ] Docker Desktop is running
- [ ] All Docker containers are running (`docker compose ps`)
- [ ] PostgreSQL is accessible (port 5432)
- [ ] Django backend is running (port 8000)
- [ ] React frontend is running (port 3000)
- [ ] Django admin is accessible (http://localhost:8000/admin/)
- [ ] Can login to Django admin with superuser
- [ ] React app loads in browser (http://localhost:3000/)
- [ ] Database migrations completed successfully
- [ ] Backend tests pass
- [ ] Frontend tests pass
- [ ] No errors in service logs

## Common Issues and Solutions

### Docker Issues

**Issue:** Docker daemon not running
```bash
# Solution: Start Docker Desktop application
```

**Issue:** Port already in use
```bash
# Solution: Stop conflicting service or change port in docker-compose.yml
lsof -i :8000  # Find process using port
kill -9 <PID>  # Kill the process
```

**Issue:** Permission denied
```bash
# Solution: Add user to docker group (Linux)
sudo usermod -aG docker $USER
newgrp docker
```

### Database Issues

**Issue:** Cannot connect to PostgreSQL
```bash
# Solution: Wait for PostgreSQL to be ready
docker compose logs postgres

# Check if PostgreSQL is healthy
docker compose ps postgres
```

**Issue:** Database does not exist
```bash
# Solution: Create database manually
docker compose exec postgres createdb -U postgres simple_lms
```

### Django Issues

**Issue:** Module not found
```bash
# Solution: Reinstall dependencies
pip install -r requirements.txt
```

**Issue:** Migration conflicts
```bash
# Solution: Reset migrations (development only)
manage migrate --fake
manage migrate
```

### React Issues

**Issue:** npm install fails
```bash
# Solution: Clear cache and reinstall
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

**Issue:** Port 3000 already in use
```bash
# Solution: Kill process or use different port
lsof -i :3000
kill -9 <PID>
```

## Next Steps

After completing setup:

1. **Read the documentation**:
   - `docker-compose-guide.md` - Docker configuration details
   - `environment-variables.md` - Environment variable reference
   - `troubleshooting.md` - Detailed troubleshooting

2. **Explore the codebase**:
   - `application/backend/` - Django backend
   - `application/frontend/` - React frontend
   - `docs/` - Project documentation

3. **Start developing**:
   - Review Phase 1 plan: `../../phase-1-foundation.md`
   - Check feature specifications: `../../features/`
   - Follow workflow guide: `../../../workflow.md`

4. **Set up CI/CD**:
   - Review `cicd-pipeline.md`
   - Configure GitHub Actions
   - Set up branch protection

## Getting Help

- **Documentation**: Check `troubleshooting.md` for detailed solutions
- **Logs**: Always check service logs first: `docker compose logs`
- **Community**: Consult project documentation in `docs/`
- **Dev Container**: Use `.devcontainer/README.md` for container-specific help

## Success Criteria

You've successfully completed setup when:

✅ All Docker services are running  
✅ Django admin is accessible  
✅ React app loads in browser  
✅ Database migrations completed  
✅ Tests pass  
✅ No errors in logs  

**Congratulations! Your development environment is ready! 🚀**

---

**Document Version:** 1.0  
**Last Updated:** 2026-03-12  
**Next Review:** After Milestone 1.1 completion
