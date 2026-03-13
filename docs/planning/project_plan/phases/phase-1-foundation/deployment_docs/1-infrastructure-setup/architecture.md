# Architecture Documentation

**Version:** 1.0  
**Last Updated:** 2026-03-12  
**Milestone:** 1.1 Infrastructure Setup

## Overview

This document provides visual representations and detailed explanations of the Simple LMS infrastructure architecture for Phase 1 (Foundation).

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Simple LMS System                            │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌────────────┐         ┌────────────┐         ┌────────────┐     │
│  │   Client   │         │   Client   │         │   Client   │     │
│  │  Browser   │         │  Browser   │         │  Browser   │     │
│  └──────┬─────┘         └──────┬─────┘         └──────┬─────┘     │
│         │                      │                       │            │
│         └──────────────────────┼───────────────────────┘            │
│                                │                                    │
│                         ┌──────▼──────┐                            │
│                         │    NGINX    │                            │
│                         │   :80/:443  │                            │
│                         │ Web Server  │                            │
│                         └──────┬──────┘                            │
│                                │                                    │
│                 ┌──────────────┴──────────────┐                    │
│                 │                              │                    │
│          ┌──────▼──────┐              ┌───────▼──────┐            │
│          │    React    │              │    Django    │            │
│          │    :3000    │              │    :8000     │            │
│          │  Frontend   │◄─────────────┤   Backend    │            │
│          │     SPA     │   REST API   │  REST API    │            │
│          └─────────────┘              └───────┬──────┘            │
│                                               │                     │
│                                        ┌──────▼──────┐             │
│                                        │ PostgreSQL  │             │
│                                        │   :5432     │             │
│                                        │  Database   │             │
│                                        └─────────────┘             │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### Component Descriptions

#### Client Browser
- **Purpose:** User interface access point
- **Technology:** Modern web browsers (Chrome, Firefox, Safari, Edge)
- **Protocols:** HTTP/HTTPS
- **Ports:** 80 (HTTP), 443 (HTTPS)

#### NGINX Web Server
- **Purpose:** Reverse proxy, static file serving, SSL termination
- **Technology:** NGINX 1.28.x
- **Responsibilities:**
  - Route requests to appropriate services
  - Serve static files (CSS, JS, images)
  - SSL/TLS termination
  - Load balancing (future)
  - Security headers
- **Ports:** 80 (HTTP), 443 (HTTPS)

#### React Frontend
- **Purpose:** Single-page application providing user interface
- **Technology:** React 19.x, TypeScript (recommended)
- **Responsibilities:**
  - Render user interface
  - Handle user interactions
  - Make API calls to backend
  - Client-side routing
  - State management
- **Port:** 3000 (development)
- **Build:** Static files served by NGINX (production)

#### Django Backend
- **Purpose:** Application server providing REST APIs
- **Technology:** Django 6.2.x, Python 3.11+, Django REST Framework
- **Responsibilities:**
  - Business logic
  - API endpoints
  - Authentication/Authorization
  - Database operations
  - Background tasks (future)
- **Port:** 8000
- **Patterns:** Repository, Service Layer, Factory

#### PostgreSQL Database
- **Purpose:** Persistent data storage
- **Technology:** PostgreSQL 17.x
- **Responsibilities:**
  - Store application data
  - Enforce data integrity
  - Handle transactions
  - Provide ACID guarantees
- **Port:** 5432
- **Extensions:** uuid-ossp, pgcrypto

## Docker Architecture

### Container Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                      Docker Host Machine                             │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │              Docker Network: simple-lms-network             │   │
│  │                    (Bridge Driver)                          │   │
│  ├────────────────────────────────────────────────────────────┤   │
│  │                                                             │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │   │
│  │  │   Container  │  │   Container  │  │   Container  │    │   │
│  │  │    NGINX     │  │    React     │  │   Django     │    │   │
│  │  │              │  │              │  │              │    │   │
│  │  │  Port: 80    │  │  Port: 3000  │  │  Port: 8000  │    │   │
│  │  │  Port: 443   │  │              │  │              │    │   │
│  │  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘    │   │
│  │         │                  │                  │            │   │
│  │         └──────────────────┼──────────────────┘            │   │
│  │                            │                               │   │
│  │                     ┌──────▼───────┐                      │   │
│  │                     │  Container   │                      │   │
│  │                     │  PostgreSQL  │                      │   │
│  │                     │              │                      │   │
│  │                     │  Port: 5432  │                      │   │
│  │                     └──────────────┘                      │   │
│  │                                                             │   │
│  └────────────────────────────────────────────────────────────┘   │
│                                                                      │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │                    Docker Volumes                           │   │
│  ├────────────────────────────────────────────────────────────┤   │
│  │                                                             │   │
│  │  • postgres-data          (Database files)                 │   │
│  │  • backend-static         (Django static files)            │   │
│  │  • backend-media          (User uploads)                   │   │
│  │  • frontend-node-modules  (Node dependencies)              │   │
│  │  • nginx-logs             (Access/error logs)              │   │
│  │                                                             │   │
│  └────────────────────────────────────────────────────────────┘   │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### Volume Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Volume Mappings                           │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Host Machine                    Docker Container           │
│  ─────────────                   ───────────────            │
│                                                              │
│  ./application/backend    ──►    /app (backend)             │
│  ./application/frontend   ──►    /app (frontend)            │
│  ./application/nginx      ──►    /etc/nginx (nginx)         │
│                                                              │
│  postgres-data (volume)   ──►    /var/lib/postgresql/data   │
│  backend-static (volume)  ──►    /app/staticfiles           │
│  backend-media (volume)   ──►    /app/media                 │
│  frontend-node-modules    ──►    /app/node_modules          │
│  nginx-logs (volume)      ──►    /var/log/nginx             │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## Network Architecture

### Network Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Request Flow                                  │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  1. Client Request                                                  │
│     │                                                                │
│     ├─► http://localhost:80/                                        │
│     │   └─► NGINX (Port 80)                                         │
│     │       └─► React Frontend (Port 3000)                          │
│     │           └─► Serves index.html                               │
│     │                                                                │
│     ├─► http://localhost:80/api/v1/...                             │
│     │   └─► NGINX (Port 80)                                         │
│     │       └─► Django Backend (Port 8000)                          │
│     │           └─► Process API request                             │
│     │               └─► Query PostgreSQL (Port 5432)                │
│     │                   └─► Return data                             │
│     │                                                                │
│     └─► http://localhost:80/static/...                             │
│         └─► NGINX (Port 80)                                         │
│             └─► Serve from /var/www/static/                        │
│                                                                      │
│  2. Development Direct Access                                       │
│     │                                                                │
│     ├─► http://localhost:3000/                                      │
│     │   └─► React Dev Server (Hot reload)                           │
│     │                                                                │
│     ├─► http://localhost:8000/api/v1/...                           │
│     │   └─► Django Dev Server                                       │
│     │                                                                │
│     └─► postgresql://localhost:5432/simple_lms                     │
│         └─► PostgreSQL (Direct connection)                          │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### Port Mapping

| Service    | Internal Port | External Port | Purpose                |
|------------|---------------|---------------|------------------------|
| NGINX      | 80            | 80            | HTTP traffic           |
| NGINX      | 443           | 443           | HTTPS traffic          |
| React      | 3000          | 3000          | Development server     |
| Django     | 8000          | 8000          | API server             |
| PostgreSQL | 5432          | 5432          | Database connections   |

## Data Flow Architecture

### Authentication Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Authentication Flow (Phase 1.2)                   │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  1. User Login                                                      │
│     │                                                                │
│     Client ──► POST /api/v1/auth/login                              │
│                {email, password}                                     │
│                │                                                     │
│                ▼                                                     │
│            Django Backend                                            │
│                │                                                     │
│                ├─► Validate credentials                             │
│                ├─► Query PostgreSQL                                 │
│                ├─► Generate JWT token                               │
│                │   (user_uuid, roles, expiration)                   │
│                └─► Return token                                     │
│                                                                      │
│  2. Authenticated Request                                           │
│     │                                                                │
│     Client ──► GET /api/v1/resource                                 │
│                Header: Authorization: Bearer <token>                │
│                │                                                     │
│                ▼                                                     │
│            Django Backend                                            │
│                │                                                     │
│                ├─► Validate token                                   │
│                ├─► Extract user_uuid                                │
│                ├─► Check permissions                                │
│                ├─► Process request                                  │
│                └─► Return response                                  │
│                                                                      │
│  3. Token Renewal                                                   │
│     │                                                                │
│     Client ──► Request with token (5 min before expiry)             │
│                │                                                     │
│                ▼                                                     │
│            Django Backend                                            │
│                │                                                     │
│                ├─► Detect renewal window                            │
│                ├─► Generate new token                               │
│                └─► Return in response header                        │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### Data Persistence Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Data Persistence Flow                             │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Write Operation:                                                   │
│  ───────────────                                                    │
│                                                                      │
│  Client ──► POST /api/v1/resource                                   │
│             {data}                                                   │
│             │                                                        │
│             ▼                                                        │
│         Django Backend                                               │
│             │                                                        │
│             ├─► Validate data (Serializer)                          │
│             ├─► Business logic (Service Layer)                      │
│             ├─► Data access (Repository Pattern)                    │
│             │   │                                                    │
│             │   ▼                                                    │
│             │   PostgreSQL                                           │
│             │   │                                                    │
│             │   ├─► BEGIN TRANSACTION                               │
│             │   ├─► INSERT/UPDATE data                              │
│             │   ├─► Validate constraints                            │
│             │   ├─► COMMIT                                          │
│             │   └─► Return result                                   │
│             │                                                        │
│             └─► Return response to client                           │
│                                                                      │
│  Read Operation:                                                    │
│  ──────────────                                                     │
│                                                                      │
│  Client ──► GET /api/v1/resource                                    │
│             │                                                        │
│             ▼                                                        │
│         Django Backend                                               │
│             │                                                        │
│             ├─► Validate permissions                                │
│             ├─► Query database (ORM)                                │
│             │   │                                                    │
│             │   ▼                                                    │
│             │   PostgreSQL                                           │
│             │   │                                                    │
│             │   ├─► Execute SELECT query                            │
│             │   ├─► Apply filters/pagination                        │
│             │   └─► Return results                                  │
│             │                                                        │
│             ├─► Serialize data                                      │
│             └─► Return JSON response                                │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

## Development vs Production Architecture

### Development Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Development Environment                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Features:                                                          │
│  • Hot reload enabled (React, Django)                               │
│  • Debug mode ON                                                    │
│  • Verbose logging                                                  │
│  • Source code bind mounts                                          │
│  • Direct port access (3000, 8000, 5432)                           │
│  • Development servers (not production-ready)                       │
│  • SQLite for quick tests (optional)                                │
│  • Email to console                                                 │
│                                                                      │
│  Security:                                                          │
│  • Relaxed CORS                                                     │
│  • Simple passwords allowed                                         │
│  • Debug toolbar enabled                                            │
│  • Detailed error pages                                             │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### Production Architecture (Phase 4)

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Production Environment                            │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Features:                                                          │
│  • Static file serving via NGINX                                    │
│  • Debug mode OFF                                                   │
│  • Structured logging (JSON)                                        │
│  • Code copied into images (no bind mounts)                         │
│  • Only NGINX ports exposed (80, 443)                               │
│  • Production servers (Gunicorn, NGINX)                             │
│  • PostgreSQL with connection pooling                               │
│  • Email via SMTP                                                   │
│                                                                      │
│  Security:                                                          │
│  • Strict CORS                                                      │
│  • Strong password requirements                                     │
│  • Debug toolbar disabled                                           │
│  • Generic error pages                                              │
│  • SSL/TLS encryption                                               │
│  • Security headers                                                 │
│  • Rate limiting                                                    │
│  • Secrets from vault                                               │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

## CI/CD Architecture

### Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    GitHub Actions Pipeline                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Trigger: git push / pull request                                   │
│     │                                                                │
│     ▼                                                                │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  Stage 1: Code Quality (Parallel)                        │      │
│  │  ├─► Python: Black, isort, Flake8, Pylint, mypy         │      │
│  │  └─► JavaScript: ESLint, Prettier, TypeScript           │      │
│  └──────────────────────────────────────────────────────────┘      │
│     │                                                                │
│     ▼                                                                │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  Stage 2: Security (Parallel)                            │      │
│  │  ├─► Python: Bandit, Safety, Snyk                       │      │
│  │  ├─► JavaScript: npm audit, Snyk                        │      │
│  │  └─► Secrets: TruffleHog                                │      │
│  └──────────────────────────────────────────────────────────┘      │
│     │                                                                │
│     ▼                                                                │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  Stage 3: Testing (Parallel)                             │      │
│  │  ├─► Backend: pytest + coverage (80%+)                  │      │
│  │  └─► Frontend: Jest + coverage (80%+)                   │      │
│  └──────────────────────────────────────────────────────────┘      │
│     │                                                                │
│     ▼                                                                │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  Stage 4: Build (Parallel)                               │      │
│  │  ├─► Backend: Docker build + Trivy scan                 │      │
│  │  └─► Frontend: Docker build + Trivy scan                │      │
│  └──────────────────────────────────────────────────────────┘      │
│     │                                                                │
│     ▼                                                                │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  Stage 5: Deploy (main branch only)                      │      │
│  │  ├─► Deploy to staging                                   │      │
│  │  ├─► Run smoke tests                                     │      │
│  │  └─► Notify team                                         │      │
│  └──────────────────────────────────────────────────────────┘      │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

## Security Architecture (Phase 1.3)

### Security Layers

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Security Architecture                             │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Layer 1: Network Security                                          │
│  ┌────────────────────────────────────────────────────────┐        │
│  │  • TLS 1.3 encryption                                  │        │
│  │  • Security headers (CSP, HSTS, X-Frame-Options)       │        │
│  │  • CORS configuration                                  │        │
│  └────────────────────────────────────────────────────────┘        │
│                                                                      │
│  Layer 2: Application Security                                      │
│  ┌────────────────────────────────────────────────────────┐        │
│  │  • Input validation                                    │        │
│  │  • Output encoding                                     │        │
│  │  • CSRF protection                                     │        │
│  │  • Rate limiting                                       │        │
│  │  • Authentication middleware                           │        │
│  └────────────────────────────────────────────────────────┘        │
│                                                                      │
│  Layer 3: Data Security                                             │
│  ┌────────────────────────────────────────────────────────┐        │
│  │  • Encryption at rest (AES-256)                        │        │
│  │  • Field-level encryption (PII)                        │        │
│  │  • Secure key management                               │        │
│  │  • Password hashing (Argon2/bcrypt)                    │        │
│  └────────────────────────────────────────────────────────┘        │
│                                                                      │
│  Layer 4: Audit & Monitoring                                        │
│  ┌────────────────────────────────────────────────────────┐        │
│  │  • Comprehensive audit logging                         │        │
│  │  • UUID tracking                                       │        │
│  │  • Structured logging (JSON)                           │        │
│  │  • Security event monitoring                           │        │
│  └────────────────────────────────────────────────────────┘        │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

## Scalability Considerations (Future)

### Horizontal Scaling (Phase 4)

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Future Scalability                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Load Balancer                                                      │
│       │                                                              │
│       ├─► NGINX Instance 1                                          │
│       ├─► NGINX Instance 2                                          │
│       └─► NGINX Instance N                                          │
│                │                                                     │
│                ├─► Django Instance 1                                │
│                ├─► Django Instance 2                                │
│                └─► Django Instance N                                │
│                         │                                            │
│                         ├─► PostgreSQL Primary                      │
│                         └─► PostgreSQL Replicas (read)              │
│                                                                      │
│  Additional Components:                                             │
│  • Redis (caching, sessions)                                        │
│  • Celery (background tasks)                                        │
│  • Message Queue (RabbitMQ/Redis)                                   │
│  • CDN (static files)                                               │
│  • Object Storage (S3 for media)                                    │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

## Monitoring Architecture (Future)

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Monitoring Stack (Phase 4)                        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Application Metrics                                                │
│       │                                                              │
│       ├─► Prometheus (metrics collection)                           │
│       ├─► Grafana (visualization)                                   │
│       └─► AlertManager (alerting)                                   │
│                                                                      │
│  Logging                                                            │
│       │                                                              │
│       ├─► Fluentd/Logstash (log aggregation)                        │
│       ├─► Elasticsearch (log storage)                               │
│       └─► Kibana (log visualization)                                │
│                                                                      │
│  Error Tracking                                                     │
│       │                                                              │
│       └─► Sentry (error monitoring)                                 │
│                                                                      │
│  Performance Monitoring                                             │
│       │                                                              │
│       └─► New Relic / DataDog (APM)                                 │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

## Summary

This architecture provides:

✅ **Separation of Concerns** - Each service has a single responsibility  
✅ **Scalability** - Can scale horizontally in future phases  
✅ **Security** - Multiple security layers from day one  
✅ **Maintainability** - Clear boundaries and interfaces  
✅ **Development Experience** - Hot reload, easy debugging  
✅ **Production Ready** - Path to production deployment  
✅ **Compliance** - FERPA and WCAG 2.2 ready architecture  

---

**Document Version:** 1.0  
**Last Updated:** 2026-03-12  
**Next Review:** After Milestone 1.1 completion
