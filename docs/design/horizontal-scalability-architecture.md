# Horizontal Scalability Architecture

## Overview

This document defines the horizontally scalable architecture for Simple LMS, designed to support growth from hundreds to hundreds of thousands of concurrent users without architectural redesign.

## Design Principles

- Stateless application tier
- Database read/write separation
- Distributed caching
- Asynchronous processing
- Auto-scaling capabilities
- No single points of failure

## Scalable Architecture Diagram

```
                    ┌─────────────────────────────────┐
                    │   Cloud Load Balancer (Layer 7) │
                    │   - Health checks               │
                    │   - SSL termination             │
                    │   - Auto-scaling triggers       │
                    └──────────────┬──────────────────┘
                                   │
            ┌──────────────────────┼──────────────────────┐
            │                      │                      │
    ┌───────▼────────┐    ┌───────▼────────┐    ┌───────▼────────┐
    │   NGINX 1      │    │   NGINX 2      │    │   NGINX N      │
    │   (Frontend)   │    │   (Frontend)   │    │   (Frontend)   │
    │   - Static     │    │   - Static     │    │   - Static     │
    │   - CDN cache  │    │   - CDN cache  │    │   - CDN cache  │
    └───────┬────────┘    └───────┬────────┘    └───────┬────────┘
            │                      │                      │
            └──────────────────────┼──────────────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │   API Gateway (Kong/Nginx)  │
                    │   - Rate limiting           │
                    │   - Request routing         │
                    │   - API versioning          │
                    └──────────────┬──────────────┘
                                   │
            ┌──────────────────────┼──────────────────────┐
            │                      │                      │
    ┌───────▼────────┐    ┌───────▼────────┐    ┌───────▼────────┐
    │   Django 1     │    │   Django 2     │    │   Django N     │
    │   (Backend)    │    │   (Backend)    │    │   (Backend)    │
    │   - Stateless  │    │   - Stateless  │    │   - Stateless  │
    │   - Auto-scale │    │   - Auto-scale │    │   - Auto-scale │
    └───────┬────────┘    └───────┬────────┘    └───────┬────────┘
            │                      │                      │
            └──────────────────────┼──────────────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │   PgBouncer Connection Pool │
                    │   - Connection pooling      │
                    │   - Query routing           │
                    └──────────────┬──────────────┘
                                   │
            ┌──────────────────────┼──────────────────────┐
            │                      │                      │
    ┌───────▼────────┐    ┌────────────────────┐ ┌──────▼─────────┐
    │  PostgreSQL    │◄───│  Replication       │ │  PostgreSQL    │
    │  Primary       │    │  (Streaming)       │─►│  Read Replica 1│
    │  (Write)       │    └────────────────────┘ └────────────────┘
    │                │                           ┌──────────────────┐
    │                │    ┌────────────────────┐ │  PostgreSQL      │
    │                │────│  Replication       │─►│  Read Replica 2  │
    └────────────────┘    └────────────────────┘ └──────────────────┘

    ┌─────────────────────────────────────────────────────────────┐
    │                    Redis Cluster                            │
    │   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
    │   │ Master 1     │  │ Master 2     │  │ Master 3     │    │
    │   │ + Replica    │  │ + Replica    │  │ + Replica    │    │
    │   └──────────────┘  └──────────────┘  └──────────────┘    │
    │   - Session storage                                         │
    │   - Application cache                                       │
    │   - Rate limiting counters                                  │
    └─────────────────────────────────────────────────────────────┘

    ┌─────────────────────────────────────────────────────────────┐
    │              Message Queue (RabbitMQ Cluster)               │
    │   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
    │   │ Node 1       │  │ Node 2       │  │ Node 3       │    │
    │   └──────────────┘  └──────────────┘  └──────────────┘    │
    │   - Async tasks                                             │
    │   - Email notifications                                     │
    │   - Report generation                                       │
    └─────────────────────────────────────────────────────────────┘

    ┌─────────────────────────────────────────────────────────────┐
    │              Celery Workers (Auto-scaling)                  │
    │   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
    │   │ Worker 1     │  │ Worker 2     │  │ Worker N     │    │
    │   └──────────────┘  └──────────────┘  └──────────────┘    │
    └─────────────────────────────────────────────────────────────┘

    ┌─────────────────────────────────────────────────────────────┐
    │              Object Storage (S3-compatible)                 │
    │   - User uploads                                            │
    │   - Course materials                                        │
    │   - Static assets                                           │
    │   - Backup storage                                          │
    └─────────────────────────────────────────────────────────────┘
```

## Component Scalability Strategy

### 1. Load Balancer Layer

**Technology**: Cloud provider load balancer (AWS ALB, GCP Load Balancer, Azure Load Balancer)

**Scalability Features**:
- Automatic health checks and failover
- SSL/TLS termination at edge
- WebSocket support for real-time features
- Geographic distribution capability
- DDoS protection integration

**Configuration**:
```yaml
load_balancer:
  type: application  # Layer 7
  health_check:
    path: /health
    interval: 30s
    timeout: 5s
    healthy_threshold: 2
    unhealthy_threshold: 3
  ssl:
    certificate: auto-managed
    protocols: [TLSv1.2, TLSv1.3]
  connection_draining: 300s
```

### 2. Frontend Layer (NGINX)

**Horizontal Scaling**:
- Auto-scaling group: 2-20 instances
- Scale up: CPU > 70% for 5 minutes
- Scale down: CPU < 30% for 10 minutes

**NGINX Configuration for Scalability**:
```nginx
# /etc/nginx/nginx.conf
worker_processes auto;
worker_rlimit_nofile 65535;

events {
    worker_connections 4096;
    use epoll;
    multi_accept on;
}

http {
    # Connection optimization
    keepalive_timeout 65;
    keepalive_requests 100;
    
    # Caching
    proxy_cache_path /var/cache/nginx levels=1:2 
                     keys_zone=api_cache:10m 
                     max_size=1g inactive=60m;
    
    # Compression
    gzip on;
    gzip_vary on;
    gzip_types text/plain text/css application/json 
               application/javascript text/xml application/xml;
    
    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
    
    upstream backend {
        least_conn;  # Load balancing algorithm
        server backend1:8000 max_fails=3 fail_timeout=30s;
        server backend2:8000 max_fails=3 fail_timeout=30s;
        server backend3:8000 max_fails=3 fail_timeout=30s;
        keepalive 32;
    }
    
    server {
        listen 80;
        
        location /api/ {
            limit_req zone=api_limit burst=20 nodelay;
            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Connection "";
            proxy_cache api_cache;
            proxy_cache_valid 200 5m;
        }
    }
}
```

### 3. API Gateway Layer

**Technology**: Kong or NGINX Plus

**Purpose**:
- Centralized API management
- Rate limiting per user/API key
- Request/response transformation
- API versioning
- Authentication validation

**Kong Configuration**:
```yaml
services:
  - name: lms-api
    url: http://backend-pool:8000
    plugins:
      - name: rate-limiting
        config:
          minute: 100
          hour: 5000
      - name: jwt
        config:
          key_claim_name: user_uuid
      - name: request-size-limiting
        config:
          allowed_payload_size: 10
      - name: response-ratelimiting
        config:
          limits:
            api_calls:
              minute: 100
```


### 4. Application Layer (Django)

**Horizontal Scaling**:
- Auto-scaling group: 3-50 instances
- Scale metrics:
  - CPU utilization > 70%
  - Request latency > 500ms (p95)
  - Active connections > 80% capacity

**Stateless Design Requirements**:
```python
# settings.py - Stateless configuration

# Session storage in Redis (not local memory)
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'default'

# Cache configuration
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': [
            'redis://redis-node1:6379/0',
            'redis://redis-node2:6379/0',
            'redis://redis-node3:6379/0',
        ],
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'CONNECTION_POOL_KWARGS': {
                'max_connections': 50,
                'retry_on_timeout': True,
            },
            'SOCKET_CONNECT_TIMEOUT': 5,
            'SOCKET_TIMEOUT': 5,
        }
    }
}

# File uploads to object storage (not local filesystem)
DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
AWS_STORAGE_BUCKET_NAME = 'simple-lms-uploads'
AWS_S3_REGION_NAME = 'us-east-1'
AWS_S3_CUSTOM_DOMAIN = f'{AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com'

# Static files on CDN
STATICFILES_STORAGE = 'storages.backends.s3boto3.S3StaticStorage'
STATIC_URL = f'https://{AWS_S3_CUSTOM_DOMAIN}/static/'

# Celery for async tasks
CELERY_BROKER_URL = 'amqp://rabbitmq-cluster:5672'
CELERY_RESULT_BACKEND = 'redis://redis-cluster:6379/1'
CELERY_TASK_ALWAYS_EAGER = False  # Never run tasks synchronously
```

**Database Connection Management**:
```python
# Database configuration for scalability
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'HOST': 'pgbouncer',  # Connection pooler
        'PORT': 6432,
        'NAME': 'simple_lms',
        'USER': 'lms_app',
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'CONN_MAX_AGE': 0,  # Let PgBouncer handle pooling
        'OPTIONS': {
            'connect_timeout': 10,
            'options': '-c statement_timeout=30000',  # 30 second timeout
        },
    },
    'read_replica': {
        'ENGINE': 'django.db.backends.postgresql',
        'HOST': 'pgbouncer-read',
        'PORT': 6432,
        'NAME': 'simple_lms',
        'USER': 'lms_app_read',
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'CONN_MAX_AGE': 0,
        'OPTIONS': {
            'connect_timeout': 10,
        },
    }
}

# Database router for read/write splitting
DATABASE_ROUTERS = ['core.routers.ReadReplicaRouter']
```

**Read Replica Router**:
```python
# core/routers.py
class ReadReplicaRouter:
    """Route read queries to read replicas, writes to primary."""
    
    def db_for_read(self, model, **hints):
        """Send read queries to read replica."""
        return 'read_replica'
    
    def db_for_write(self, model, **hints):
        """Send write queries to primary."""
        return 'default'
    
    def allow_relation(self, obj1, obj2, **hints):
        """Allow relations between objects."""
        return True
    
    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """Only run migrations on primary."""
        return db == 'default'
```

**Gunicorn Configuration**:
```python
# gunicorn.conf.py
import multiprocessing

# Worker configuration
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = 'gevent'  # Async worker for better concurrency
worker_connections = 1000
max_requests = 1000  # Restart workers after N requests
max_requests_jitter = 50  # Add randomness to prevent thundering herd

# Timeouts
timeout = 30
graceful_timeout = 30
keepalive = 5

# Logging
accesslog = '-'
errorlog = '-'
loglevel = 'info'
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Server mechanics
preload_app = True  # Load application before forking workers
daemon = False
pidfile = None
```

### 5. Database Layer

**PostgreSQL Primary-Replica Architecture**:

**Primary Database**:
- Handles all write operations
- Single source of truth
- Streaming replication to replicas

**Read Replicas**:
- Handle read-only queries
- 2-5 replicas depending on read load
- Asynchronous replication (acceptable for most reads)
- Synchronous replication for critical reads

**PgBouncer Configuration**:
```ini
# /etc/pgbouncer/pgbouncer.ini
[databases]
simple_lms = host=postgres-primary port=5432 dbname=simple_lms pool_size=25
simple_lms_read = host=postgres-read-lb port=5432 dbname=simple_lms pool_size=50

[pgbouncer]
listen_addr = 0.0.0.0
listen_port = 6432
auth_type = md5
auth_file = /etc/pgbouncer/userlist.txt

# Connection pooling
pool_mode = transaction  # Best for Django
max_client_conn = 1000
default_pool_size = 25
reserve_pool_size = 5
reserve_pool_timeout = 3

# Timeouts
server_idle_timeout = 600
server_lifetime = 3600
server_connect_timeout = 15
query_timeout = 30
query_wait_timeout = 120

# Logging
log_connections = 1
log_disconnections = 1
log_pooler_errors = 1
```

**PostgreSQL Primary Configuration**:
```conf
# postgresql.conf - Optimized for write performance

# Memory settings
shared_buffers = 4GB
effective_cache_size = 12GB
maintenance_work_mem = 1GB
work_mem = 64MB

# WAL settings for replication
wal_level = replica
max_wal_senders = 10
max_replication_slots = 10
wal_keep_size = 1GB

# Checkpoint settings
checkpoint_timeout = 15min
checkpoint_completion_target = 0.9
max_wal_size = 4GB
min_wal_size = 1GB

# Connection settings
max_connections = 200
superuser_reserved_connections = 3

# Query optimization
random_page_cost = 1.1  # For SSD
effective_io_concurrency = 200
```

**PostgreSQL Replica Configuration**:
```conf
# postgresql.conf - Optimized for read performance

# Memory settings (can be more aggressive)
shared_buffers = 8GB
effective_cache_size = 24GB
work_mem = 128MB

# Replication
hot_standby = on
max_standby_streaming_delay = 30s
hot_standby_feedback = on

# Connection settings
max_connections = 400  # More than primary for read load
```

**Database Scaling Strategy**:
```yaml
scaling_thresholds:
  add_read_replica:
    - cpu_utilization > 70% on existing replicas
    - connection_count > 80% of max_connections
    - query_latency_p95 > 100ms
  
  vertical_scaling_primary:
    - write_iops > 80% of provisioned
    - cpu_utilization > 80% sustained
    - connection_pool_exhaustion events
  
  consider_sharding:
    - database_size > 1TB
    - write_throughput cannot be handled by single primary
    - geographic distribution requirements
```


### 6. Caching Layer (Redis Cluster)

**Redis Cluster Configuration**:

**Purpose**:
- Session storage
- Application cache
- Rate limiting counters
- Real-time data
- Pub/Sub for notifications

**Cluster Setup**:
```yaml
redis_cluster:
  nodes: 6  # 3 masters + 3 replicas
  master_nodes:
    - redis-master-1:6379
    - redis-master-2:6379
    - redis-master-3:6379
  replica_nodes:
    - redis-replica-1:6379
    - redis-replica-2:6379
    - redis-replica-3:6379
  
  configuration:
    maxmemory: 4gb
    maxmemory-policy: allkeys-lru
    cluster-enabled: yes
    cluster-node-timeout: 5000
    appendonly: yes
    appendfsync: everysec
```

**Redis Configuration**:
```conf
# redis.conf
# Memory management
maxmemory 4gb
maxmemory-policy allkeys-lru

# Persistence
save 900 1
save 300 10
save 60 10000
appendonly yes
appendfsync everysec

# Cluster
cluster-enabled yes
cluster-config-file nodes.conf
cluster-node-timeout 5000
cluster-require-full-coverage no

# Performance
tcp-backlog 511
timeout 0
tcp-keepalive 300
```

**Caching Strategy**:
```python
# core/cache.py
from django.core.cache import cache
from functools import wraps
import hashlib
import json

def cache_result(timeout=300, key_prefix=''):
    """Decorator to cache function results."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key
            cache_key = f"{key_prefix}:{func.__name__}:{_generate_key(args, kwargs)}"
            
            # Try to get from cache
            result = cache.get(cache_key)
            if result is not None:
                return result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache.set(cache_key, result, timeout)
            return result
        return wrapper
    return decorator

def _generate_key(args, kwargs):
    """Generate cache key from arguments."""
    key_data = json.dumps({'args': args, 'kwargs': kwargs}, sort_keys=True)
    return hashlib.md5(key_data.encode()).hexdigest()

# Usage example
@cache_result(timeout=600, key_prefix='course')
def get_course_details(course_id):
    return Course.objects.select_related('instructor').get(id=course_id)
```

**Cache Invalidation**:
```python
# core/signals.py
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.core.cache import cache

@receiver([post_save, post_delete], sender=Course)
def invalidate_course_cache(sender, instance, **kwargs):
    """Invalidate course cache on updates."""
    cache_keys = [
        f'course:get_course_details:{instance.id}',
        f'course:list_courses:*',
        f'student:courses:{instance.id}:*',
    ]
    cache.delete_many(cache_keys)
```

### 7. Message Queue Layer (RabbitMQ)

**RabbitMQ Cluster Configuration**:

**Purpose**:
- Asynchronous task processing
- Email notifications
- Report generation
- Data exports
- Third-party integrations

**Cluster Setup**:
```yaml
rabbitmq_cluster:
  nodes:
    - rabbitmq-1
    - rabbitmq-2
    - rabbitmq-3
  
  configuration:
    cluster_partition_handling: autoheal
    queue_master_locator: min-masters
    vm_memory_high_watermark: 0.6
    disk_free_limit: 2GB
```

**RabbitMQ Configuration**:
```conf
# rabbitmq.conf
cluster_partition_handling = autoheal
queue_master_locator = min-masters
vm_memory_high_watermark.relative = 0.6
disk_free_limit.absolute = 2GB

# Management
management.load_definitions = /etc/rabbitmq/definitions.json
```

**Queue Definitions**:
```json
{
  "queues": [
    {
      "name": "high_priority",
      "durable": true,
      "arguments": {
        "x-max-priority": 10,
        "x-message-ttl": 3600000
      }
    },
    {
      "name": "default",
      "durable": true,
      "arguments": {
        "x-message-ttl": 86400000
      }
    },
    {
      "name": "low_priority",
      "durable": true,
      "arguments": {
        "x-message-ttl": 172800000
      }
    }
  ],
  "exchanges": [
    {
      "name": "tasks",
      "type": "topic",
      "durable": true
    }
  ]
}
```

### 8. Async Worker Layer (Celery)

**Celery Configuration**:
```python
# celery.py
from celery import Celery
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('simple_lms')
app.config_from_object('django.conf:settings', namespace='CELERY')

# Task routing
app.conf.task_routes = {
    'core.tasks.send_email': {'queue': 'high_priority'},
    'core.tasks.generate_report': {'queue': 'low_priority'},
    'core.tasks.process_upload': {'queue': 'default'},
}

# Task priorities
app.conf.task_default_priority = 5
app.conf.task_acks_late = True
app.conf.task_reject_on_worker_lost = True

# Worker configuration
app.conf.worker_prefetch_multiplier = 4
app.conf.worker_max_tasks_per_child = 1000

# Result backend
app.conf.result_expires = 3600
app.conf.result_backend_transport_options = {
    'master_name': 'mymaster',
    'retry_on_timeout': True,
}

app.autodiscover_tasks()
```

**Worker Scaling Strategy**:
```yaml
celery_workers:
  high_priority:
    min_workers: 2
    max_workers: 10
    concurrency: 4
    scale_up_threshold:
      queue_length: 100
      wait_time: 60s
  
  default:
    min_workers: 3
    max_workers: 20
    concurrency: 8
    scale_up_threshold:
      queue_length: 500
      wait_time: 120s
  
  low_priority:
    min_workers: 1
    max_workers: 5
    concurrency: 4
    scale_up_threshold:
      queue_length: 1000
      wait_time: 300s
```

**Example Async Tasks**:
```python
# core/tasks.py
from celery import shared_task
from django.core.mail import send_mail
from django.db import transaction

@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_email(self, recipient, subject, message):
    """Send email asynchronously."""
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email='noreply@simplelms.edu',
            recipient_list=[recipient],
            fail_silently=False,
        )
    except Exception as exc:
        raise self.retry(exc=exc)

@shared_task(bind=True, max_retries=3)
def generate_grade_report(self, course_id, user_uuid):
    """Generate grade report asynchronously."""
    try:
        # Generate report
        report = GradeReportGenerator(course_id, user_uuid).generate()
        
        # Upload to S3
        report_url = upload_to_s3(report, f'reports/{user_uuid}/{course_id}.pdf')
        
        # Notify user
        send_email.delay(
            recipient=get_user_email(user_uuid),
            subject='Your grade report is ready',
            message=f'Download your report: {report_url}'
        )
    except Exception as exc:
        raise self.retry(exc=exc)

@shared_task
def cleanup_old_sessions():
    """Periodic task to clean up expired sessions."""
    from django.contrib.sessions.models import Session
    Session.objects.filter(expire_date__lt=timezone.now()).delete()
```


### 9. Object Storage Layer

**S3-Compatible Storage**:

**Purpose**:
- User file uploads
- Course materials (videos, PDFs, etc.)
- Static assets
- Database backups
- Log archives

**Configuration**:
```python
# settings.py
AWS_STORAGE_BUCKET_NAME = 'simple-lms-uploads'
AWS_S3_REGION_NAME = 'us-east-1'
AWS_S3_CUSTOM_DOMAIN = f'{AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com'
AWS_S3_OBJECT_PARAMETERS = {
    'CacheControl': 'max-age=86400',
}
AWS_DEFAULT_ACL = None
AWS_S3_FILE_OVERWRITE = False
AWS_QUERYSTRING_AUTH = True
AWS_QUERYSTRING_EXPIRE = 3600

# Separate buckets for different content types
BUCKETS = {
    'uploads': 'simple-lms-uploads',
    'static': 'simple-lms-static',
    'media': 'simple-lms-media',
    'backups': 'simple-lms-backups',
}
```

**CDN Integration**:
```python
# Use CloudFront for static assets
AWS_S3_CUSTOM_DOMAIN = 'd1234567890.cloudfront.net'
STATIC_URL = f'https://{AWS_S3_CUSTOM_DOMAIN}/static/'
MEDIA_URL = f'https://{AWS_S3_CUSTOM_DOMAIN}/media/'
```

**File Upload Handler**:
```python
# core/storage.py
from storages.backends.s3boto3 import S3Boto3Storage

class PublicMediaStorage(S3Boto3Storage):
    """Storage for public media files."""
    bucket_name = 'simple-lms-media'
    file_overwrite = False
    default_acl = 'public-read'

class PrivateMediaStorage(S3Boto3Storage):
    """Storage for private user uploads."""
    bucket_name = 'simple-lms-uploads'
    file_overwrite = False
    default_acl = 'private'
    querystring_auth = True
    querystring_expire = 3600

class StaticStorage(S3Boto3Storage):
    """Storage for static files."""
    bucket_name = 'simple-lms-static'
    default_acl = 'public-read'
    querystring_auth = False
```

## Auto-Scaling Configuration

### Application Auto-Scaling

**Docker Compose with Swarm Mode**:
```yaml
# docker-compose.yml
version: '3.8'

services:
  backend:
    image: simple-lms-backend:latest
    deploy:
      replicas: 3
      update_config:
        parallelism: 1
        delay: 10s
        order: start-first
      rollback_config:
        parallelism: 1
        delay: 5s
      restart_policy:
        condition: on-failure
        delay: 5s
        max_attempts: 3
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  frontend:
    image: simple-lms-frontend:latest
    deploy:
      replicas: 2
      update_config:
        parallelism: 1
        delay: 10s
      resources:
        limits:
          cpus: '1'
          memory: 512M
        reservations:
          cpus: '0.5'
          memory: 256M

  celery-worker:
    image: simple-lms-backend:latest
    command: celery -A config worker -Q default -c 8
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

**Kubernetes Auto-Scaling**:
```yaml
# k8s/backend-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
    spec:
      containers:
      - name: backend
        image: simple-lms-backend:latest
        resources:
          requests:
            cpu: 1000m
            memory: 1Gi
          limits:
            cpu: 2000m
            memory: 2Gi
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: backend-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: backend
  minReplicas: 3
  maxReplicas: 50
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
  - type: Pods
    pods:
      metric:
        name: http_requests_per_second
      target:
        type: AverageValue
        averageValue: "1000"
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
      - type: Percent
        value: 50
        periodSeconds: 60
    scaleUp:
      stabilizationWindowSeconds: 0
      policies:
      - type: Percent
        value: 100
        periodSeconds: 30
      - type: Pods
        value: 4
        periodSeconds: 30
      selectPolicy: Max
```

## Performance Optimization

### Database Query Optimization

**Query Patterns**:
```python
# Bad: N+1 query problem
courses = Course.objects.all()
for course in courses:
    print(course.instructor.name)  # Separate query for each course

# Good: Use select_related for foreign keys
courses = Course.objects.select_related('instructor').all()
for course in courses:
    print(course.instructor.name)  # Single query with JOIN

# Good: Use prefetch_related for many-to-many
courses = Course.objects.prefetch_related('students').all()
for course in courses:
    print(course.students.count())  # Efficient prefetch

# Good: Use only() to fetch specific fields
courses = Course.objects.only('id', 'title', 'instructor_id').all()

# Good: Use defer() to exclude large fields
courses = Course.objects.defer('description', 'syllabus').all()
```

**Database Indexing Strategy**:
```python
# models.py
from django.db import models

class Course(models.Model):
    title = models.CharField(max_length=200, db_index=True)
    code = models.CharField(max_length=20, unique=True, db_index=True)
    instructor = models.ForeignKey('User', on_delete=models.PROTECT, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['instructor', 'created_at']),
            models.Index(fields=['title', 'code']),
            models.Index(fields=['-created_at']),  # For ordering
        ]
```

### API Response Optimization

**Pagination**:
```python
# views.py
from rest_framework.pagination import CursorPagination

class CoursePagination(CursorPagination):
    page_size = 50
    page_size_query_param = 'page_size'
    max_page_size = 100
    ordering = '-created_at'

class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    pagination_class = CoursePagination
```

**Response Compression**:
```python
# middleware.py
from django.middleware.gzip import GZipMiddleware

MIDDLEWARE = [
    'django.middleware.gzip.GZipMiddleware',  # Add at top
    # ... other middleware
]
```

**API Response Caching**:
```python
# views.py
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator

class CourseViewSet(viewsets.ModelViewSet):
    @method_decorator(cache_page(60 * 5))  # Cache for 5 minutes
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
```


## Monitoring and Observability

### Health Check Endpoints

```python
# core/views.py
from django.http import JsonResponse
from django.db import connection
from django.core.cache import cache
import redis

def health_check(request):
    """Basic health check for load balancer."""
    return JsonResponse({'status': 'healthy'}, status=200)

def ready_check(request):
    """Readiness check - verify dependencies."""
    checks = {
        'database': check_database(),
        'cache': check_cache(),
        'message_queue': check_rabbitmq(),
    }
    
    all_healthy = all(checks.values())
    status_code = 200 if all_healthy else 503
    
    return JsonResponse({
        'status': 'ready' if all_healthy else 'not_ready',
        'checks': checks
    }, status=status_code)

def check_database():
    """Check database connectivity."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return True
    except Exception:
        return False

def check_cache():
    """Check Redis connectivity."""
    try:
        cache.set('health_check', 'ok', 10)
        return cache.get('health_check') == 'ok'
    except Exception:
        return False

def check_rabbitmq():
    """Check RabbitMQ connectivity."""
    try:
        from celery import current_app
        conn = current_app.connection()
        conn.ensure_connection(max_retries=1)
        return True
    except Exception:
        return False
```

### Metrics Collection

**Prometheus Metrics**:
```python
# core/metrics.py
from prometheus_client import Counter, Histogram, Gauge
import time

# Request metrics
request_count = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

request_duration = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration',
    ['method', 'endpoint']
)

# Database metrics
db_query_count = Counter(
    'db_queries_total',
    'Total database queries',
    ['operation', 'model']
)

db_query_duration = Histogram(
    'db_query_duration_seconds',
    'Database query duration',
    ['operation', 'model']
)

# Cache metrics
cache_hits = Counter('cache_hits_total', 'Total cache hits')
cache_misses = Counter('cache_misses_total', 'Total cache misses')

# Active connections
active_connections = Gauge('active_connections', 'Active connections')

# Middleware for metrics
class MetricsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        start_time = time.time()
        
        response = self.get_response(request)
        
        duration = time.time() - start_time
        request_count.labels(
            method=request.method,
            endpoint=request.path,
            status=response.status_code
        ).inc()
        
        request_duration.labels(
            method=request.method,
            endpoint=request.path
        ).observe(duration)
        
        return response
```

### Distributed Tracing

**OpenTelemetry Integration**:
```python
# settings.py
from opentelemetry import trace
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.instrumentation.django import DjangoInstrumentor
from opentelemetry.instrumentation.psycopg2 import Psycopg2Instrumentor
from opentelemetry.instrumentation.redis import RedisInstrumentor

# Configure tracing
trace.set_tracer_provider(TracerProvider())
jaeger_exporter = JaegerExporter(
    agent_host_name='jaeger',
    agent_port=6831,
)
trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(jaeger_exporter)
)

# Auto-instrument
DjangoInstrumentor().instrument()
Psycopg2Instrumentor().instrument()
RedisInstrumentor().instrument()
```

### Logging Strategy

**Structured Logging**:
```python
# settings.py
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'json': {
            '()': 'pythonjsonlogger.jsonlogger.JsonFormatter',
            'format': '%(asctime)s %(name)s %(levelname)s %(message)s'
        }
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'json',
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/var/log/simple-lms/app.log',
            'maxBytes': 10485760,  # 10MB
            'backupCount': 10,
            'formatter': 'json',
        }
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
        },
        'core': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
        }
    }
}
```

**Contextual Logging**:
```python
# core/logging.py
import logging
import json
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)

class RequestLoggingMiddleware(MiddlewareMixin):
    """Add request context to all logs."""
    
    def process_request(self, request):
        request.log_context = {
            'request_id': request.META.get('HTTP_X_REQUEST_ID'),
            'user_uuid': getattr(request.user, 'uuid', None),
            'ip_address': self.get_client_ip(request),
            'user_agent': request.META.get('HTTP_USER_AGENT'),
        }
    
    def process_response(self, request, response):
        if hasattr(request, 'log_context'):
            logger.info('request_completed', extra={
                **request.log_context,
                'method': request.method,
                'path': request.path,
                'status_code': response.status_code,
            })
        return response
    
    @staticmethod
    def get_client_ip(request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR')
```

## Disaster Recovery and High Availability

### Database Backup Strategy

**Automated Backups**:
```bash
#!/bin/bash
# backup-postgres.sh

BACKUP_DIR="/backups/postgres"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/simple_lms_$TIMESTAMP.sql.gz"

# Create backup
pg_dump -h postgres-primary -U postgres simple_lms | gzip > $BACKUP_FILE

# Upload to S3
aws s3 cp $BACKUP_FILE s3://simple-lms-backups/postgres/

# Keep only last 30 days locally
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete

# Verify backup
if [ $? -eq 0 ]; then
    echo "Backup successful: $BACKUP_FILE"
else
    echo "Backup failed!" >&2
    exit 1
fi
```

**Point-in-Time Recovery**:
```yaml
postgres_backup:
  full_backup:
    schedule: "0 2 * * *"  # Daily at 2 AM
    retention: 30 days
  
  wal_archiving:
    enabled: true
    archive_command: "aws s3 cp %p s3://simple-lms-backups/wal/%f"
    retention: 7 days
  
  pitr_capability: true
```

### Failover Strategy

**PostgreSQL Automatic Failover**:
```yaml
# Using Patroni for automatic failover
patroni:
  scope: simple-lms-cluster
  name: postgres-1
  
  restapi:
    listen: 0.0.0.0:8008
    connect_address: postgres-1:8008
  
  etcd:
    hosts: etcd-1:2379,etcd-2:2379,etcd-3:2379
  
  bootstrap:
    dcs:
      ttl: 30
      loop_wait: 10
      retry_timeout: 10
      maximum_lag_on_failover: 1048576
      postgresql:
        use_pg_rewind: true
        parameters:
          max_connections: 200
          shared_buffers: 4GB
  
  postgresql:
    listen: 0.0.0.0:5432
    connect_address: postgres-1:5432
    data_dir: /var/lib/postgresql/data
    authentication:
      replication:
        username: replicator
        password: ${REPLICATION_PASSWORD}
      superuser:
        username: postgres
        password: ${POSTGRES_PASSWORD}
```

### Multi-Region Deployment

**Active-Active Configuration**:
```yaml
regions:
  us-east-1:
    primary: true
    services:
      - load_balancer
      - frontend
      - backend
      - postgres_primary
      - redis_cluster
      - rabbitmq_cluster
  
  us-west-2:
    primary: false
    services:
      - load_balancer
      - frontend
      - backend
      - postgres_replica
      - redis_cluster
      - rabbitmq_cluster
  
  eu-west-1:
    primary: false
    services:
      - load_balancer
      - frontend
      - backend
      - postgres_replica
      - redis_cluster
      - rabbitmq_cluster

routing:
  strategy: latency-based
  health_check_interval: 30s
  failover_threshold: 3
```


## Cost Optimization

### Resource Right-Sizing

**Development Environment**:
```yaml
environment: development
resources:
  frontend: 1 instance (t3.small)
  backend: 2 instances (t3.medium)
  postgres: 1 instance (db.t3.medium)
  redis: 1 instance (cache.t3.micro)
  rabbitmq: 1 instance (t3.small)
  
estimated_monthly_cost: $200-300
```

**Staging Environment**:
```yaml
environment: staging
resources:
  frontend: 2 instances (t3.medium)
  backend: 3 instances (t3.large)
  postgres: 1 primary + 1 replica (db.t3.large)
  redis: 3 node cluster (cache.t3.small)
  rabbitmq: 3 node cluster (t3.medium)
  
estimated_monthly_cost: $800-1000
```

**Production Environment (Small)**:
```yaml
environment: production_small
users: up to 5,000 concurrent
resources:
  load_balancer: Application Load Balancer
  frontend: 3-10 instances (t3.large)
  backend: 5-20 instances (c5.xlarge)
  postgres: 1 primary + 2 replicas (db.r5.2xlarge)
  redis: 6 node cluster (cache.r5.large)
  rabbitmq: 3 node cluster (t3.large)
  celery_workers: 5-15 instances (c5.large)
  
estimated_monthly_cost: $3,000-5,000
```

**Production Environment (Large)**:
```yaml
environment: production_large
users: up to 50,000 concurrent
resources:
  load_balancer: Application Load Balancer (multi-AZ)
  frontend: 10-30 instances (c5.xlarge)
  backend: 20-50 instances (c5.2xlarge)
  postgres: 1 primary + 5 replicas (db.r5.4xlarge)
  redis: 6 node cluster (cache.r5.2xlarge)
  rabbitmq: 5 node cluster (c5.xlarge)
  celery_workers: 15-40 instances (c5.xlarge)
  
estimated_monthly_cost: $15,000-25,000
```

### Auto-Scaling Policies

**Cost-Aware Scaling**:
```python
# scaling_policy.py
scaling_policies = {
    'business_hours': {
        'schedule': '8:00-18:00 Mon-Fri',
        'min_instances': {
            'backend': 10,
            'frontend': 5,
            'celery': 8
        },
        'max_instances': {
            'backend': 50,
            'frontend': 30,
            'celery': 40
        }
    },
    'off_hours': {
        'schedule': '18:00-8:00 Mon-Fri, All day Sat-Sun',
        'min_instances': {
            'backend': 3,
            'frontend': 2,
            'celery': 2
        },
        'max_instances': {
            'backend': 20,
            'frontend': 10,
            'celery': 15
        }
    },
    'peak_periods': {
        'schedule': 'First week of semester, Registration periods',
        'min_instances': {
            'backend': 20,
            'frontend': 10,
            'celery': 15
        },
        'max_instances': {
            'backend': 100,
            'frontend': 50,
            'celery': 60
        }
    }
}
```

### Spot Instance Strategy

**Mixed Instance Policy**:
```yaml
# For non-critical workloads
celery_workers:
  on_demand_percentage: 30
  spot_percentage: 70
  instance_types:
    - c5.large
    - c5.xlarge
    - c5a.large
    - c5a.xlarge
  
  spot_allocation_strategy: capacity-optimized
  spot_max_price: 0.10  # per hour

frontend:
  on_demand_percentage: 50
  spot_percentage: 50
  instance_types:
    - t3.large
    - t3.xlarge
    - t3a.large

backend:
  on_demand_percentage: 70  # More critical
  spot_percentage: 30
  instance_types:
    - c5.xlarge
    - c5.2xlarge
```

## Security Considerations

### Network Security

**VPC Configuration**:
```yaml
vpc:
  cidr: 10.0.0.0/16
  
  subnets:
    public:
      - 10.0.1.0/24  # AZ-1
      - 10.0.2.0/24  # AZ-2
      - 10.0.3.0/24  # AZ-3
    
    private_app:
      - 10.0.11.0/24  # AZ-1
      - 10.0.12.0/24  # AZ-2
      - 10.0.13.0/24  # AZ-3
    
    private_data:
      - 10.0.21.0/24  # AZ-1
      - 10.0.22.0/24  # AZ-2
      - 10.0.23.0/24  # AZ-3
  
  security_groups:
    load_balancer:
      ingress:
        - port: 443, source: 0.0.0.0/0
        - port: 80, source: 0.0.0.0/0
      egress:
        - port: all, destination: private_app
    
    frontend:
      ingress:
        - port: 80, source: load_balancer
      egress:
        - port: 8000, destination: backend
    
    backend:
      ingress:
        - port: 8000, source: frontend
      egress:
        - port: 5432, destination: postgres
        - port: 6379, destination: redis
        - port: 5672, destination: rabbitmq
    
    postgres:
      ingress:
        - port: 5432, source: backend
        - port: 5432, source: pgbouncer
      egress: []
    
    redis:
      ingress:
        - port: 6379, source: backend
      egress: []
    
    rabbitmq:
      ingress:
        - port: 5672, source: backend
        - port: 15672, source: management_subnet
      egress: []
```

### Rate Limiting

**Multi-Layer Rate Limiting**:
```python
# Rate limiting at multiple layers

# 1. Load Balancer Level (AWS WAF)
waf_rules:
  - name: rate_limit_per_ip
    limit: 2000 requests per 5 minutes
    action: block
  
  - name: rate_limit_api
    limit: 100 requests per minute per IP
    action: block

# 2. API Gateway Level (Kong)
kong_rate_limits:
  anonymous:
    minute: 20
    hour: 500
  
  authenticated:
    minute: 100
    hour: 5000
  
  premium:
    minute: 500
    hour: 20000

# 3. Application Level (Django)
# settings.py
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '20/minute',
        'user': '100/minute',
        'burst': '10/second',
    }
}
```

## Testing Scalability

### Load Testing Strategy

**Locust Load Test**:
```python
# locustfile.py
from locust import HttpUser, task, between
import random

class LMSUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        """Login before starting tasks."""
        response = self.client.post("/api/v1/auth/login/student", json={
            "email": f"student{random.randint(1, 10000)}@example.edu",
            "password": "testpass123"
        })
        self.token = response.json().get('token')
        self.client.headers.update({'Authorization': f'Bearer {self.token}'})
    
    @task(3)
    def view_courses(self):
        """View course list."""
        self.client.get("/api/v1/courses")
    
    @task(2)
    def view_course_detail(self):
        """View specific course."""
        course_id = random.randint(1, 100)
        self.client.get(f"/api/v1/courses/{course_id}")
    
    @task(1)
    def view_grades(self):
        """View grades."""
        self.client.get("/api/v1/student/grades")
    
    @task(1)
    def submit_assignment(self):
        """Submit assignment."""
        assignment_id = random.randint(1, 50)
        self.client.post(f"/api/v1/assignments/{assignment_id}/submit", json={
            "content": "Test submission"
        })
```

**Load Test Scenarios**:
```bash
# Baseline test - 100 users
locust -f locustfile.py --host=https://staging.simplelms.edu \
       --users 100 --spawn-rate 10 --run-time 10m

# Stress test - 1000 users
locust -f locustfile.py --host=https://staging.simplelms.edu \
       --users 1000 --spawn-rate 50 --run-time 30m

# Spike test - sudden load increase
locust -f locustfile.py --host=https://staging.simplelms.edu \
       --users 5000 --spawn-rate 500 --run-time 5m

# Endurance test - sustained load
locust -f locustfile.py --host=https://staging.simplelms.edu \
       --users 500 --spawn-rate 25 --run-time 4h
```

### Performance Benchmarks

**Target Metrics**:
```yaml
performance_targets:
  api_response_time:
    p50: < 100ms
    p95: < 200ms
    p99: < 500ms
  
  page_load_time:
    p50: < 1s
    p95: < 2s
    p99: < 3s
  
  database_query_time:
    p50: < 50ms
    p95: < 100ms
    p99: < 200ms
  
  throughput:
    requests_per_second: > 1000
    concurrent_users: > 10000
  
  availability:
    uptime: 99.9%
    max_downtime_per_month: 43 minutes
  
  error_rate:
    target: < 0.1%
    alert_threshold: > 1%
```

## Migration Strategy

### Zero-Downtime Deployment

**Blue-Green Deployment**:
```yaml
deployment_strategy: blue_green

steps:
  1_prepare_green:
    - Deploy new version to green environment
    - Run database migrations (backward compatible)
    - Warm up caches
    - Run smoke tests
  
  2_switch_traffic:
    - Update load balancer to route 10% traffic to green
    - Monitor metrics for 5 minutes
    - If healthy, route 50% traffic to green
    - Monitor metrics for 5 minutes
    - If healthy, route 100% traffic to green
  
  3_cleanup:
    - Keep blue environment for 1 hour
    - If no issues, decommission blue
    - If issues, instant rollback to blue
```

**Database Migration Strategy**:
```python
# Backward-compatible migrations

# Step 1: Add new column (nullable)
class Migration(migrations.Migration):
    operations = [
        migrations.AddField(
            model_name='course',
            name='new_field',
            field=models.CharField(max_length=100, null=True),
        ),
    ]

# Step 2: Deploy application code that writes to both old and new
# (Deploy and run for a few days)

# Step 3: Backfill data
class Migration(migrations.Migration):
    operations = [
        migrations.RunPython(backfill_new_field),
    ]

# Step 4: Make field non-nullable
class Migration(migrations.Migration):
    operations = [
        migrations.AlterField(
            model_name='course',
            name='new_field',
            field=models.CharField(max_length=100),
        ),
    ]

# Step 5: Remove old field (after all code updated)
class Migration(migrations.Migration):
    operations = [
        migrations.RemoveField(
            model_name='course',
            name='old_field',
        ),
    ]
```

## Conclusion

This architecture provides:

- **Horizontal scalability**: All layers can scale independently
- **No single points of failure**: Redundancy at every layer
- **Cost efficiency**: Auto-scaling based on demand
- **High availability**: 99.9%+ uptime capability
- **Performance**: Sub-200ms API response times at scale
- **Security**: Defense in depth with multiple security layers
- **Observability**: Comprehensive monitoring and tracing

The design supports growth from hundreds to hundreds of thousands of users without architectural changes, only resource scaling.

## References

- [12-Factor App Methodology](https://12factor.net/)
- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)
- [PostgreSQL High Availability](https://www.postgresql.org/docs/current/high-availability.html)
- [Redis Cluster Specification](https://redis.io/topics/cluster-spec)
- [RabbitMQ Clustering Guide](https://www.rabbitmq.com/clustering.html)
- [Django Performance Optimization](https://docs.djangoproject.com/en/stable/topics/performance/)
- [Kubernetes Best Practices](https://kubernetes.io/docs/concepts/configuration/overview/)

## Contact

For architecture questions:
- **Email**: dsmith.techie+simple-lms@gmail.com
- **Subject**: [SCALABILITY] Your question
