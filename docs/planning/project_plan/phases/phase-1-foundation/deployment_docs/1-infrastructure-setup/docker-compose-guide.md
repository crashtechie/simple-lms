# Docker Compose Configuration Guide

**Version:** 1.0  
**Last Updated:** 2026-03-12  
**Milestone:** 1.1 Infrastructure Setup

## Overview

This guide provides detailed documentation of the Docker Compose configuration for Simple LMS. It explains each service, configuration option, and how services interact.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    Docker Network                        │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────┐         ┌──────────┐         ┌─────────┐ │
│  │  NGINX   │────────▶│  React   │────────▶│ Django  │ │
│  │  :80     │         │  :3000   │         │  :8000  │ │
│  │  :443    │         │          │         │         │ │
│  └──────────┘         └──────────┘         └────┬────┘ │
│                                                  │      │
│                                            ┌─────▼────┐ │
│                                            │PostgreSQL│ │
│                                            │  :5432   │ │
│                                            └──────────┘ │
└─────────────────────────────────────────────────────────┘
```

## Complete docker-compose.yml

```yaml
version: '3.8'

services:
  # PostgreSQL Database
  postgres:
    image: postgres:17-alpine
    container_name: simple-lms-postgres
    restart: unless-stopped
    volumes:
      - postgres-data:/var/lib/postgresql/data
      - ./application/database/init:/docker-entrypoint-initdb.d:ro
    environment:
      POSTGRES_DB: ${POSTGRES_DB:-simple_lms}
      POSTGRES_USER: ${POSTGRES_USER:-postgres}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-postgres}
      POSTGRES_INITDB_ARGS: "--encoding=UTF8 --locale=en_US.UTF-8"
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER:-postgres}"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - simple-lms-network
    command:
      - "postgres"
      - "-c"
      - "max_connections=200"
      - "-c"
      - "shared_buffers=256MB"
      - "-c"
      - "effective_cache_size=1GB"
      - "-c"
      - "log_statement=all"
      - "-c"
      - "log_duration=on"

  # Django Backend
  backend:
    build:
      context: ./application/backend
      dockerfile: Dockerfile
      args:
        PYTHON_VERSION: 3.11
    container_name: simple-lms-backend
    restart: unless-stopped
    volumes:
      - ./application/backend:/app:cached
      - backend-static:/app/staticfiles
      - backend-media:/app/media
    environment:
      DJANGO_SETTINGS_MODULE: ${DJANGO_SETTINGS_MODULE:-config.settings.development}
      DJANGO_SECRET_KEY: ${DJANGO_SECRET_KEY}
      DJANGO_DEBUG: ${DJANGO_DEBUG:-True}
      DJANGO_ALLOWED_HOSTS: ${DJANGO_ALLOWED_HOSTS:-localhost,127.0.0.1}
      DATABASE_URL: ${DATABASE_URL:-postgresql://postgres:postgres@postgres:5432/simple_lms}
      POSTGRES_HOST: ${POSTGRES_HOST:-postgres}
      POSTGRES_PORT: ${POSTGRES_PORT:-5432}
      POSTGRES_DB: ${POSTGRES_DB:-simple_lms}
      POSTGRES_USER: ${POSTGRES_USER:-postgres}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-postgres}
      ENCRYPTION_KEY: ${ENCRYPTION_KEY}
      PYTHONUNBUFFERED: 1
      PYTHONDONTWRITEBYTECODE: 1
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
    networks:
      - simple-lms-network
    command: python manage.py runserver 0.0.0.0:8000

  # React Frontend
  frontend:
    build:
      context: ./application/frontend
      dockerfile: Dockerfile
      args:
        NODE_VERSION: 20
    container_name: simple-lms-frontend
    restart: unless-stopped
    volumes:
      - ./application/frontend:/app:cached
      - frontend-node-modules:/app/node_modules
    environment:
      NODE_ENV: ${NODE_ENV:-development}
      REACT_APP_API_URL: ${REACT_APP_API_URL:-http://localhost:8000}
      REACT_APP_ENV: ${REACT_APP_ENV:-development}
      CHOKIDAR_USEPOLLING: true
    ports:
      - "3000:3000"
    depends_on:
      - backend
    networks:
      - simple-lms-network
    command: npm start

  # NGINX Web Server
  nginx:
    image: nginx:1.28-alpine
    container_name: simple-lms-nginx
    restart: unless-stopped
    volumes:
      - ./application/nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./application/nginx/conf.d:/etc/nginx/conf.d:ro
      - backend-static:/var/www/static:ro
      - backend-media:/var/www/media:ro
      - nginx-logs:/var/log/nginx
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - backend
      - frontend
    networks:
      - simple-lms-network

networks:
  simple-lms-network:
    driver: bridge
    name: simple-lms-network

volumes:
  postgres-data:
    name: simple-lms-postgres-data
  backend-static:
    name: simple-lms-backend-static
  backend-media:
    name: simple-lms-backend-media
  frontend-node-modules:
    name: simple-lms-frontend-node-modules
  nginx-logs:
    name: simple-lms-nginx-logs
```

## Service Details

### PostgreSQL Service

**Purpose:** Database server for storing application data

**Configuration:**
- **Image:** `postgres:17-alpine` - Lightweight PostgreSQL 17
- **Container Name:** `simple-lms-postgres`
- **Restart Policy:** `unless-stopped` - Auto-restart except when manually stopped
- **Port:** `5432:5432` - Exposed for local development tools

**Volumes:**
- `postgres-data:/var/lib/postgresql/data` - Persistent database storage
- `./application/database/init:/docker-entrypoint-initdb.d:ro` - Initialization scripts

**Environment Variables:**
- `POSTGRES_DB` - Database name (default: simple_lms)
- `POSTGRES_USER` - Database user (default: postgres)
- `POSTGRES_PASSWORD` - Database password (default: postgres)
- `POSTGRES_INITDB_ARGS` - Initialization arguments (UTF-8, en_US locale)

**Health Check:**
```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U postgres"]
  interval: 10s
  timeout: 5s
  retries: 5
```
- Checks every 10 seconds if PostgreSQL is ready
- Times out after 5 seconds
- Retries 5 times before marking unhealthy

**Performance Tuning:**
```yaml
command:
  - "postgres"
  - "-c" "max_connections=200"        # Maximum concurrent connections
  - "-c" "shared_buffers=256MB"       # Memory for caching
  - "-c" "effective_cache_size=1GB"   # OS cache estimate
  - "-c" "log_statement=all"          # Log all SQL statements
  - "-c" "log_duration=on"            # Log query duration
```

**Security Considerations:**
- Change default password in production
- Use secrets management for credentials
- Enable SSL/TLS in production
- Restrict network access

### Django Backend Service

**Purpose:** Python/Django application server providing REST APIs

**Configuration:**
- **Build Context:** `./application/backend`
- **Dockerfile:** Custom Django Dockerfile
- **Container Name:** `simple-lms-backend`
- **Port:** `8000:8000` - Django development server

**Volumes:**
- `./application/backend:/app:cached` - Source code (hot-reload enabled)
- `backend-static:/app/staticfiles` - Collected static files
- `backend-media:/app/media` - User-uploaded media files

**Environment Variables:**
- `DJANGO_SETTINGS_MODULE` - Settings module path
- `DJANGO_SECRET_KEY` - Secret key for cryptographic signing
- `DJANGO_DEBUG` - Debug mode (True for development)
- `DJANGO_ALLOWED_HOSTS` - Allowed host headers
- `DATABASE_URL` - Database connection string
- `ENCRYPTION_KEY` - Key for field-level encryption
- `PYTHONUNBUFFERED` - Disable Python output buffering
- `PYTHONDONTWRITEBYTECODE` - Don't create .pyc files

**Dependencies:**
```yaml
depends_on:
  postgres:
    condition: service_healthy
```
- Waits for PostgreSQL to be healthy before starting

**Development Command:**
```yaml
command: python manage.py runserver 0.0.0.0:8000
```
- Runs Django development server
- Binds to all interfaces (0.0.0.0)
- Auto-reloads on code changes

**Production Considerations:**
- Use Gunicorn or uWSGI instead of runserver
- Set DEBUG=False
- Configure proper ALLOWED_HOSTS
- Use environment-specific settings

### React Frontend Service

**Purpose:** React single-page application

**Configuration:**
- **Build Context:** `./application/frontend`
- **Dockerfile:** Custom Node.js Dockerfile
- **Container Name:** `simple-lms-frontend`
- **Port:** `3000:3000` - React development server

**Volumes:**
- `./application/frontend:/app:cached` - Source code (hot-reload enabled)
- `frontend-node-modules:/app/node_modules` - Node dependencies (performance)

**Environment Variables:**
- `NODE_ENV` - Node environment (development/production)
- `REACT_APP_API_URL` - Backend API URL
- `REACT_APP_ENV` - Application environment
- `CHOKIDAR_USEPOLLING` - Enable file watching in Docker

**Dependencies:**
```yaml
depends_on:
  - backend
```
- Starts after backend service

**Development Command:**
```yaml
command: npm start
```
- Runs React development server
- Hot module replacement enabled
- Auto-reloads on code changes

**Production Considerations:**
- Build static files: `npm run build`
- Serve via NGINX
- Enable production optimizations
- Configure proper API URLs

### NGINX Service

**Purpose:** Web server and reverse proxy

**Configuration:**
- **Image:** `nginx:1.28-alpine` - Lightweight NGINX
- **Container Name:** `simple-lms-nginx`
- **Ports:** `80:80`, `443:443` - HTTP and HTTPS

**Volumes:**
- `./application/nginx/nginx.conf:/etc/nginx/nginx.conf:ro` - Main config
- `./application/nginx/conf.d:/etc/nginx/conf.d:ro` - Site configs
- `backend-static:/var/www/static:ro` - Django static files
- `backend-media:/var/www/media:ro` - Django media files
- `nginx-logs:/var/log/nginx` - Access and error logs

**Dependencies:**
```yaml
depends_on:
  - backend
  - frontend
```
- Starts after backend and frontend

**Purpose in Development:**
- Reverse proxy to backend and frontend
- Serve static files
- SSL/TLS termination (if configured)

**Production Considerations:**
- Configure SSL certificates
- Enable gzip compression
- Set up caching headers
- Configure rate limiting
- Enable security headers

## Networks

### simple-lms-network

**Type:** Bridge network

**Purpose:** Isolate Simple LMS services from other Docker containers

**Configuration:**
```yaml
networks:
  simple-lms-network:
    driver: bridge
    name: simple-lms-network
```

**Benefits:**
- Service discovery by name (e.g., `postgres`, `backend`)
- Network isolation
- Custom DNS resolution
- Traffic control

## Volumes

### Named Volumes

**postgres-data:**
- **Purpose:** Persistent PostgreSQL data
- **Location:** Docker managed
- **Backup:** Required for production

**backend-static:**
- **Purpose:** Django collected static files
- **Shared with:** NGINX service
- **Generated by:** `manage collectstatic`

**backend-media:**
- **Purpose:** User-uploaded files
- **Shared with:** NGINX service
- **Backup:** Required for production

**frontend-node-modules:**
- **Purpose:** Node.js dependencies
- **Performance:** Faster than bind mount
- **Regenerated:** On dependency changes

**nginx-logs:**
- **Purpose:** NGINX access and error logs
- **Monitoring:** Should be monitored in production
- **Rotation:** Configure log rotation

### Bind Mounts

**Source code mounts:**
```yaml
- ./application/backend:/app:cached
- ./application/frontend:/app:cached
```
- **Purpose:** Hot-reload during development
- **Performance:** `:cached` flag for better performance on macOS
- **Production:** Don't use bind mounts, copy code into image

## Common Commands

### Starting Services

```bash
# Start all services
docker-compose up

# Start in detached mode
docker-compose up -d

# Start specific service
docker-compose up backend

# Rebuild and start
docker-compose up --build

# Force recreate containers
docker-compose up --force-recreate
```

### Stopping Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Stop specific service
docker-compose stop backend

# Remove stopped containers
docker-compose rm
```

### Viewing Logs

```bash
# View all logs
docker-compose logs

# Follow logs
docker-compose logs -f

# View specific service logs
docker-compose logs backend

# Last 100 lines
docker-compose logs --tail=100
```

### Executing Commands

```bash
# Execute command in running container
docker-compose exec backend python manage.py migrate

# Execute command in new container
docker-compose run backend python manage.py createsuperuser

# Open shell
docker-compose exec backend bash
docker-compose exec postgres psql -U postgres
```

### Service Management

```bash
# Restart service
docker-compose restart backend

# Pause service
docker-compose pause backend

# Unpause service
docker-compose unpause backend

# View service status
docker-compose ps

# View service processes
docker-compose top
```

### Building Images

```bash
# Build all images
docker-compose build

# Build specific service
docker-compose build backend

# Build without cache
docker-compose build --no-cache

# Pull latest images
docker-compose pull
```

## Environment-Specific Configurations

### Development (docker-compose.yml)

- Hot-reload enabled
- Debug mode on
- Verbose logging
- Exposed ports for debugging
- Bind mounts for source code

### Testing (docker-compose.test.yml)

```yaml
# Override for testing
services:
  backend:
    environment:
      DJANGO_SETTINGS_MODULE: config.settings.test
    command: pytest
  
  postgres:
    tmpfs:
      - /var/lib/postgresql/data  # In-memory database
```

### Production (docker-compose.prod.yml)

```yaml
# Override for production
services:
  backend:
    environment:
      DJANGO_DEBUG: "False"
    command: gunicorn config.wsgi:application
    restart: always
  
  frontend:
    build:
      target: production
    command: serve -s build
```

## Best Practices

### Security

1. **Never commit secrets** - Use `.env` file (gitignored)
2. **Use secrets management** - Docker secrets or external vault
3. **Minimal base images** - Use Alpine variants
4. **Non-root users** - Run containers as non-root
5. **Network isolation** - Use custom networks
6. **Read-only mounts** - Use `:ro` flag where possible

### Performance

1. **Volume caching** - Use `:cached` on macOS
2. **Named volumes** - For node_modules and dependencies
3. **Multi-stage builds** - Smaller final images
4. **Layer caching** - Order Dockerfile commands properly
5. **Resource limits** - Set memory and CPU limits

### Maintenance

1. **Version pinning** - Pin image versions
2. **Health checks** - Define for all services
3. **Logging** - Configure proper log drivers
4. **Monitoring** - Use Docker stats and metrics
5. **Backups** - Regular volume backups

## Troubleshooting

See `troubleshooting.md` for detailed solutions to common issues.

---

**Document Version:** 1.0  
**Last Updated:** 2026-03-12  
**Next Review:** After Milestone 1.1 completion
