# Troubleshooting Guide

**Version:** 1.0  
**Last Updated:** 2026-03-12  
**Milestone:** 1.1 Infrastructure Setup

## Overview

This guide provides solutions to common issues encountered during Simple LMS infrastructure setup and development. Issues are organized by category for easy navigation.

## Quick Diagnostic Commands

Run these commands to gather information about your environment:

```bash
# Check Docker status
docker --version
docker-compose --version
docker ps
docker-compose ps

# Check service logs
docker-compose logs --tail=50

# Check system resources
docker stats --no-stream

# Check network connectivity
docker network ls
docker network inspect simple-lms-network

# Check volumes
docker volume ls
docker volume inspect simple-lms-postgres-data
```

## Docker Issues

### Issue: Docker daemon not running

**Symptoms:**
```
Cannot connect to the Docker daemon at unix:///var/run/docker.sock
```

**Solutions:**

**macOS/Windows:**
```bash
# Start Docker Desktop application
open -a Docker  # macOS
# Or launch Docker Desktop from Applications
```

**Linux:**
```bash
# Start Docker service
sudo systemctl start docker

# Enable Docker to start on boot
sudo systemctl enable docker

# Check status
sudo systemctl status docker
```

**Verification:**
```bash
docker ps
# Should show running containers or empty list (not error)
```

---

### Issue: Port already in use

**Symptoms:**
```
Error starting userland proxy: listen tcp 0.0.0.0:8000: bind: address already in use
```

**Solutions:**

**Find process using port:**
```bash
# macOS/Linux
lsof -i :8000
netstat -tulpn | grep 8000

# Windows
netstat -ano | findstr :8000
```

**Kill process:**
```bash
# macOS/Linux
kill -9 <PID>

# Windows
taskkill /PID <PID> /F
```

**Change port in docker-compose.yml:**
```yaml
services:
  backend:
    ports:
      - "8001:8000"  # Use different external port
```

---

### Issue: Permission denied

**Symptoms:**
```
Got permission denied while trying to connect to the Docker daemon socket
```

**Solutions:**

**Linux:**
```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Apply group changes
newgrp docker

# Verify
groups
```

**macOS/Windows:**
- Docker Desktop should handle permissions automatically
- Try restarting Docker Desktop

---

### Issue: Containers keep restarting

**Symptoms:**
```
simple-lms-backend    Restarting (1) 5 seconds ago
```

**Solutions:**

**Check logs:**
```bash
docker-compose logs backend
```

**Common causes:**
1. **Application crash** - Fix code errors
2. **Missing dependencies** - Rebuild image
3. **Database not ready** - Check health checks
4. **Environment variables** - Verify .env file

**Fix:**
```bash
# Rebuild containers
docker-compose down
docker-compose build --no-cache
docker-compose up
```

---

### Issue: Out of disk space

**Symptoms:**
```
no space left on device
```

**Solutions:**

**Check disk usage:**
```bash
docker system df
```

**Clean up:**
```bash
# Remove unused containers
docker container prune

# Remove unused images
docker image prune -a

# Remove unused volumes
docker volume prune

# Remove everything unused
docker system prune -a --volumes
```

**Warning:** This will remove all unused Docker resources.

---

## Database Issues

### Issue: Cannot connect to PostgreSQL

**Symptoms:**
```
psql: error: connection to server at "localhost" (127.0.0.1), port 5432 failed
```

**Solutions:**

**Check PostgreSQL is running:**
```bash
docker-compose ps postgres
# Should show "running" status
```

**Check PostgreSQL logs:**
```bash
docker-compose logs postgres
```

**Wait for PostgreSQL to be ready:**
```bash
# PostgreSQL takes 10-30 seconds to start
docker-compose logs -f postgres
# Wait for "database system is ready to accept connections"
```

**Test connection:**
```bash
# From host
psql -h localhost -U postgres -d simple_lms

# From container
docker-compose exec postgres psql -U postgres -d simple_lms
```

**Check health:**
```bash
docker-compose exec postgres pg_isready -U postgres
```

---

### Issue: Database does not exist

**Symptoms:**
```
FATAL: database "simple_lms" does not exist
```

**Solutions:**

**Create database:**
```bash
docker-compose exec postgres createdb -U postgres simple_lms
```

**Or recreate from scratch:**
```bash
# Stop and remove volumes
docker-compose down -v

# Start fresh
docker-compose up -d postgres

# Wait for ready
docker-compose logs -f postgres

# Create database
docker-compose exec postgres createdb -U postgres simple_lms
```

---

### Issue: Migration errors

**Symptoms:**
```
django.db.migrations.exceptions.InconsistentMigrationHistory
```

**Solutions:**

**Development environment (safe to reset):**
```bash
# Stop services
docker-compose down

# Remove database volume
docker volume rm simple-lms-postgres-data

# Start fresh
docker-compose up -d postgres

# Run migrations
docker-compose exec backend python manage.py migrate
```

**Production environment (preserve data):**
```bash
# Backup database first!
docker-compose exec postgres pg_dump -U postgres simple_lms > backup.sql

# Fix migrations manually
docker-compose exec backend python manage.py showmigrations
docker-compose exec backend python manage.py migrate --fake <app> <migration>
```

---

### Issue: Too many connections

**Symptoms:**
```
FATAL: sorry, too many clients already
```

**Solutions:**

**Check current connections:**
```bash
docker-compose exec postgres psql -U postgres -c "SELECT count(*) FROM pg_stat_activity;"
```

**Increase max_connections:**

Edit `docker-compose.yml`:
```yaml
postgres:
  command:
    - "postgres"
    - "-c"
    - "max_connections=300"  # Increase from 200
```

**Restart:**
```bash
docker-compose restart postgres
```

---

## Django Issues

### Issue: Module not found

**Symptoms:**
```
ModuleNotFoundError: No module named 'django'
```

**Solutions:**

**Rebuild container:**
```bash
docker-compose build backend
docker-compose up -d backend
```

**Install dependencies:**
```bash
docker-compose exec backend pip install -r requirements.txt
```

**Check Python path:**
```bash
docker-compose exec backend python -c "import sys; print(sys.path)"
```

---

### Issue: Static files not found

**Symptoms:**
```
GET /static/admin/css/base.css 404
```

**Solutions:**

**Collect static files:**
```bash
docker-compose exec backend python manage.py collectstatic --noinput
```

**Check static files volume:**
```bash
docker volume inspect simple-lms-backend-static
```

**Verify NGINX configuration:**
```bash
docker-compose exec nginx cat /etc/nginx/conf.d/default.conf
```

---

### Issue: CSRF verification failed

**Symptoms:**
```
Forbidden (403): CSRF verification failed
```

**Solutions:**

**Check CSRF settings:**
```python
# In settings.py
CSRF_TRUSTED_ORIGINS = [
    'http://localhost:3000',
    'http://127.0.0.1:3000',
]
```

**Clear cookies:**
- Clear browser cookies for localhost
- Try incognito/private mode

**Check CORS settings:**
```python
CORS_ALLOWED_ORIGINS = [
    'http://localhost:3000',
    'http://127.0.0.1:3000',
]
```

---

### Issue: Secret key not set

**Symptoms:**
```
django.core.exceptions.ImproperlyConfigured: The SECRET_KEY setting must not be empty
```

**Solutions:**

**Generate secret key:**
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

**Add to .env:**
```bash
DJANGO_SECRET_KEY=your-generated-secret-key-here
```

**Restart:**
```bash
docker-compose restart backend
```

---

## React Issues

### Issue: npm install fails

**Symptoms:**
```
npm ERR! code EINTEGRITY
npm ERR! sha512-... integrity checksum failed
```

**Solutions:**

**Clear cache and reinstall:**
```bash
cd application/frontend
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

**Or in container:**
```bash
docker-compose exec frontend sh -c "rm -rf node_modules package-lock.json && npm cache clean --force && npm install"
```

---

### Issue: Port 3000 already in use

**Symptoms:**
```
Something is already running on port 3000
```

**Solutions:**

**Find and kill process:**
```bash
# macOS/Linux
lsof -i :3000
kill -9 <PID>

# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

**Use different port:**

Edit `docker-compose.yml`:
```yaml
frontend:
  ports:
    - "3001:3000"
  environment:
    PORT: 3000  # Internal port stays same
```

---

### Issue: Module not found in React

**Symptoms:**
```
Module not found: Can't resolve 'react-router-dom'
```

**Solutions:**

**Install missing package:**
```bash
cd application/frontend
npm install react-router-dom
```

**Or in container:**
```bash
docker-compose exec frontend npm install react-router-dom
```

**Rebuild if needed:**
```bash
docker-compose build frontend
docker-compose up -d frontend
```

---

### Issue: Hot reload not working

**Symptoms:**
- Code changes don't trigger reload
- Need to manually refresh browser

**Solutions:**

**Enable polling:**

In `.env`:
```bash
CHOKIDAR_USEPOLLING=true
```

**Check volume mount:**
```yaml
# In docker-compose.yml
frontend:
  volumes:
    - ./application/frontend:/app:cached  # :cached for macOS
```

**Restart:**
```bash
docker-compose restart frontend
```

---

## NGINX Issues

### Issue: 502 Bad Gateway

**Symptoms:**
```
502 Bad Gateway
nginx/1.28.0
```

**Solutions:**

**Check backend is running:**
```bash
docker-compose ps backend
curl http://localhost:8000/admin/
```

**Check NGINX logs:**
```bash
docker-compose logs nginx
```

**Check NGINX configuration:**
```bash
docker-compose exec nginx nginx -t
```

**Common causes:**
1. Backend not running
2. Wrong upstream address
3. Backend crashed

**Fix:**
```bash
docker-compose restart backend nginx
```

---

### Issue: 404 Not Found for static files

**Symptoms:**
```
GET /static/admin/css/base.css 404
```

**Solutions:**

**Check static volume:**
```bash
docker volume inspect simple-lms-backend-static
```

**Collect static files:**
```bash
docker-compose exec backend python manage.py collectstatic --noinput
```

**Check NGINX config:**
```nginx
location /static/ {
    alias /var/www/static/;
}
```

**Restart NGINX:**
```bash
docker-compose restart nginx
```

---

## Network Issues

### Issue: Services cannot communicate

**Symptoms:**
```
django.db.utils.OperationalError: could not translate host name "postgres" to address
```

**Solutions:**

**Check network:**
```bash
docker network ls
docker network inspect simple-lms-network
```

**Verify services are on same network:**
```bash
docker-compose ps
```

**Recreate network:**
```bash
docker-compose down
docker network rm simple-lms-network
docker-compose up -d
```

---

### Issue: Cannot access from host

**Symptoms:**
- Can't access http://localhost:8000
- Connection refused

**Solutions:**

**Check port mapping:**
```bash
docker-compose ps
# Should show 0.0.0.0:8000->8000/tcp
```

**Check firewall:**
```bash
# macOS
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate

# Linux
sudo ufw status
```

**Test from inside container:**
```bash
docker-compose exec backend curl http://localhost:8000
```

---

## Performance Issues

### Issue: Slow startup

**Symptoms:**
- Services take minutes to start
- High CPU usage

**Solutions:**

**Check resource allocation:**
```bash
docker stats
```

**Increase Docker resources:**
- Docker Desktop → Preferences → Resources
- Increase CPUs: 4+
- Increase Memory: 8GB+

**Use volume caching:**
```yaml
volumes:
  - ./application/backend:/app:cached  # macOS
```

**Disable unnecessary services:**
```bash
# Start only what you need
docker-compose up postgres backend
```

---

### Issue: High memory usage

**Symptoms:**
```
docker stats shows high memory usage
```

**Solutions:**

**Set memory limits:**
```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 1G
```

**Check for memory leaks:**
```bash
docker-compose logs backend | grep -i memory
```

**Restart services:**
```bash
docker-compose restart
```

---

## Dev Container Issues

### Issue: Container won't start in VS Code

**Symptoms:**
- "Failed to connect to container"
- Container exits immediately

**Solutions:**

**Check Docker is running:**
```bash
docker ps
```

**Rebuild container:**
- Press `F1`
- Type "Dev Containers: Rebuild Container"
- Wait for rebuild

**Check logs:**
- View → Output
- Select "Dev Containers" from dropdown

**Try manual start:**
```bash
cd .devcontainer
docker-compose up
```

---

### Issue: Extensions not installing

**Symptoms:**
- VS Code extensions missing in container
- Extension installation fails

**Solutions:**

**Rebuild container:**
```bash
# In VS Code
F1 → Dev Containers: Rebuild Container Without Cache
```

**Check devcontainer.json:**
```json
{
  "extensions": [
    "ms-python.python",
    // ... other extensions
  ]
}
```

**Install manually:**
- Open Extensions panel
- Search and install missing extensions

---

## Environment Variable Issues

### Issue: Environment variables not loading

**Symptoms:**
- Variables have default values
- KeyError for required variables

**Solutions:**

**Check .env file exists:**
```bash
ls -la .env
```

**Check .env file location:**
- Must be in project root
- Same directory as docker-compose.yml

**Check .env syntax:**
```bash
# Correct
DJANGO_DEBUG=True

# Wrong (no spaces around =)
DJANGO_DEBUG = True
```

**Restart services:**
```bash
docker-compose down
docker-compose up -d
```

**Verify variables loaded:**
```bash
docker-compose exec backend env | grep DJANGO
```

---

## Testing Issues

### Issue: Tests fail in CI but pass locally

**Symptoms:**
- Tests pass on local machine
- Fail in GitHub Actions

**Solutions:**

**Check Python version:**
```yaml
# In CI workflow
python-version: '3.11'  # Match local version
```

**Check dependencies:**
```bash
# Ensure requirements.txt is up to date
pip freeze > requirements.txt
```

**Check environment:**
```yaml
# In CI workflow
env:
  DJANGO_SETTINGS_MODULE: config.settings.test
```

**Run tests in Docker locally:**
```bash
docker-compose run backend pytest
```

---

### Issue: Coverage below threshold

**Symptoms:**
```
Coverage 75% is below 80% threshold
```

**Solutions:**

**Check coverage report:**
```bash
pytest --cov=. --cov-report=html
open htmlcov/index.html
```

**Add missing tests:**
- Focus on untested modules
- Add tests for edge cases

**Exclude non-code files:**
```ini
# In .coveragerc or pyproject.toml
[coverage:run]
omit =
    */tests/*
    */migrations/*
    */venv/*
```

---

## Getting More Help

### Collect Diagnostic Information

```bash
# Create diagnostic report
cat > diagnostic-report.txt << EOF
=== System Information ===
$(uname -a)

=== Docker Version ===
$(docker --version)
$(docker-compose --version)

=== Running Containers ===
$(docker-compose ps)

=== Service Logs (last 50 lines) ===
$(docker-compose logs --tail=50)

=== Disk Usage ===
$(docker system df)

=== Network ===
$(docker network ls)

=== Volumes ===
$(docker volume ls)
EOF

cat diagnostic-report.txt
```

### Resources

- **Documentation:** Check other deployment docs in this directory
- **GitHub Issues:** Search existing issues
- **Docker Docs:** https://docs.docker.com/
- **Django Docs:** https://docs.djangoproject.com/
- **React Docs:** https://react.dev/

### Reporting Issues

When reporting issues, include:
1. Error message (full stack trace)
2. Steps to reproduce
3. Expected vs actual behavior
4. Environment (OS, Docker version)
5. Relevant logs
6. Diagnostic report (see above)

---

**Document Version:** 1.0  
**Last Updated:** 2026-03-12  
**Next Review:** After Milestone 1.1 completion
