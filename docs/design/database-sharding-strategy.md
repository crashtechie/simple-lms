# Database Sharding Strategy

## Overview

This document outlines the database sharding strategy for Simple LMS when single-database architecture reaches its limits (typically >1TB data or >10,000 writes/second).

## When to Consider Sharding

**Indicators**:
- Database size exceeds 1TB
- Write throughput exceeds single server capacity
- Query performance degradation despite optimization
- Connection pool exhaustion
- Backup/restore times become unacceptable (>4 hours)
- Geographic distribution requirements

**Before Sharding**:
Exhaust these options first:
1. Vertical scaling (larger database instance)
2. Read replicas (already implemented)
3. Query optimization and indexing
4. Caching layer enhancement
5. Archiving old data

## Sharding Strategy

### Shard Key Selection

**Primary Shard Key: Institution ID**

Rationale:
- Most queries are institution-scoped
- Natural data isolation
- FERPA compliance (data separation)
- Minimal cross-shard queries
- Easy to balance

```python
# models.py
class Institution(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=200)
    shard_id = models.IntegerField()  # Which shard this institution is on
    
    class Meta:
        db_table = 'institutions'
        # This table exists on ALL shards and global DB


class Course(models.Model):
    id = models.BigAutoField(primary_key=True)
    institution = models.ForeignKey(Institution, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    # ... other fields
    
    class Meta:
        db_table = 'courses'

class User(models.Model):
    uuid = models.UUIDField(primary_key=True, default=uuid.uuid4)
    institution = models.ForeignKey(Institution, on_delete=models.CASCADE)
    email = models.EmailField()
    # ... other fields
    
    class Meta:
        db_table = 'users'
```

### Shard Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Global Database                          │
│  - Institution metadata (with shard_id)                     │
│  - User authentication (email -> institution -> shard)      │
│  - Cross-shard reporting aggregates                         │
└─────────────────────────────────────────────────────────────┘

┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   Shard 1       │  │   Shard 2       │  │   Shard N       │
│                 │  │                 │  │                 │
│ Institutions:   │  │ Institutions:   │  │ Institutions:   │
│ 1-1000          │  │ 1001-2000       │  │ N-N+1000        │
│                 │  │                 │  │                 │
│ + Read Replicas │  │ + Read Replicas │  │ + Read Replicas │
└─────────────────┘  └─────────────────┘  └─────────────────┘
```

### Database Router

```python
# core/db_router.py
class ShardRouter:
    """Route database queries to appropriate shard."""
    
    # Tables that exist on all shards
    SHARDED_MODELS = {
        'Course', 'User', 'Enrollment', 'Assignment', 
        'Grade', 'Submission', 'Announcement'
    }
    
    # Tables that only exist in global database
    GLOBAL_MODELS = {
        'Institution', 'SystemConfig', 'GlobalAuditLog'
    }
    
    def db_for_read(self, model, **hints):
        """Determine which database to use for reads."""
        model_name = model.__name__
        
        # Global models always go to global DB
        if model_name in self.GLOBAL_MODELS:
            return 'global'
        
        # Sharded models need institution context
        if model_name in self.SHARDED_MODELS:
            institution_id = self._get_institution_id(hints)
            if institution_id:
                shard_id = self._get_shard_for_institution(institution_id)
                return f'shard_{shard_id}_read'
        
        return 'default'
    
    def db_for_write(self, model, **hints):
        """Determine which database to use for writes."""
        model_name = model.__name__
        
        if model_name in self.GLOBAL_MODELS:
            return 'global'
        
        if model_name in self.SHARDED_MODELS:
            institution_id = self._get_institution_id(hints)
            if institution_id:
                shard_id = self._get_shard_for_institution(institution_id)
                return f'shard_{shard_id}'
        
        return 'default'
    
    def allow_relation(self, obj1, obj2, **hints):
        """Allow relations only within same shard."""
        # Always allow relations with global models
        if obj1._meta.model_name in self.GLOBAL_MODELS:
            return True
        if obj2._meta.model_name in self.GLOBAL_MODELS:
            return True
        
        # For sharded models, ensure same institution
        if hasattr(obj1, 'institution_id') and hasattr(obj2, 'institution_id'):
            return obj1.institution_id == obj2.institution_id
        
        return None
    
    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """Control which migrations run on which database."""
        if db == 'global':
            return model_name in self.GLOBAL_MODELS
        elif db.startswith('shard_'):
            return model_name in self.SHARDED_MODELS
        return True
    
    @staticmethod
    def _get_institution_id(hints):
        """Extract institution_id from hints."""
        instance = hints.get('instance')
        if instance and hasattr(instance, 'institution_id'):
            return instance.institution_id
        
        # Check for institution_id in query filters
        if 'institution_id' in hints:
            return hints['institution_id']
        
        return None
    
    @staticmethod
    @cache_result(timeout=3600, key_prefix='shard_mapping')
    def _get_shard_for_institution(institution_id):
        """Get shard ID for institution (cached)."""
        from django.db import connections
        
        with connections['global'].cursor() as cursor:
            cursor.execute(
                "SELECT shard_id FROM institutions WHERE id = %s",
                [institution_id]
            )
            row = cursor.fetchone()
            return row[0] if row else 1
```

### Shard-Aware Middleware

```python
# core/middleware.py
class ShardMiddleware:
    """Add shard context to requests."""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Extract institution from JWT token
        if hasattr(request, 'user') and request.user.is_authenticated:
            request.institution_id = request.user.institution_id
            request.shard_id = self._get_shard_for_institution(
                request.user.institution_id
            )
        
        response = self.get_response(request)
        return response
    
    @staticmethod
    @cache_result(timeout=3600)
    def _get_shard_for_institution(institution_id):
        """Get shard ID for institution."""
        from core.models import Institution
        institution = Institution.objects.using('global').get(id=institution_id)
        return institution.shard_id
```

### Shard-Aware QuerySet

```python
# core/managers.py
class ShardAwareManager(models.Manager):
    """Manager that automatically routes to correct shard."""
    
    def get_queryset(self):
        """Get queryset with shard routing."""
        qs = super().get_queryset()
        
        # Get institution_id from thread-local storage
        institution_id = get_current_institution_id()
        if institution_id:
            qs = qs.filter(institution_id=institution_id)
        
        return qs

# Usage in models
class Course(models.Model):
    institution = models.ForeignKey(Institution, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    
    objects = ShardAwareManager()
    
    class Meta:
        db_table = 'courses'
```

### Thread-Local Context

```python
# core/context.py
import threading

_thread_locals = threading.local()

def set_current_institution_id(institution_id):
    """Set institution_id for current thread."""
    _thread_locals.institution_id = institution_id

def get_current_institution_id():
    """Get institution_id for current thread."""
    return getattr(_thread_locals, 'institution_id', None)

def clear_current_institution_id():
    """Clear institution_id for current thread."""
    if hasattr(_thread_locals, 'institution_id'):
        del _thread_locals.institution_id

# Context manager for shard operations
class ShardContext:
    """Context manager for shard-specific operations."""
    
    def __init__(self, institution_id):
        self.institution_id = institution_id
        self.previous_institution_id = None
    
    def __enter__(self):
        self.previous_institution_id = get_current_institution_id()
        set_current_institution_id(self.institution_id)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.previous_institution_id:
            set_current_institution_id(self.previous_institution_id)
        else:
            clear_current_institution_id()

# Usage
with ShardContext(institution_id=123):
    courses = Course.objects.all()  # Automatically routed to correct shard
```

## Cross-Shard Queries

### Scatter-Gather Pattern

```python
# core/queries.py
from concurrent.futures import ThreadPoolExecutor, as_completed

def cross_shard_query(model_class, filters, shard_ids=None):
    """Execute query across multiple shards."""
    if shard_ids is None:
        shard_ids = get_all_shard_ids()
    
    results = []
    
    with ThreadPoolExecutor(max_workers=len(shard_ids)) as executor:
        futures = {
            executor.submit(
                _query_shard, model_class, filters, shard_id
            ): shard_id
            for shard_id in shard_ids
        }
        
        for future in as_completed(futures):
            shard_id = futures[future]
            try:
                shard_results = future.result()
                results.extend(shard_results)
            except Exception as e:
                logger.error(f"Error querying shard {shard_id}: {e}")
    
    return results

def _query_shard(model_class, filters, shard_id):
    """Query a single shard."""
    db_alias = f'shard_{shard_id}_read'
    return list(model_class.objects.using(db_alias).filter(**filters))

# Usage
all_courses = cross_shard_query(
    Course,
    {'status': 'active'},
    shard_ids=[1, 2, 3]
)
```

### Aggregation Across Shards

```python
# core/aggregation.py
def aggregate_across_shards(model_class, aggregation, filters=None):
    """Perform aggregation across all shards."""
    shard_ids = get_all_shard_ids()
    shard_results = []
    
    for shard_id in shard_ids:
        db_alias = f'shard_{shard_id}_read'
        qs = model_class.objects.using(db_alias)
        
        if filters:
            qs = qs.filter(**filters)
        
        result = qs.aggregate(**aggregation)
        shard_results.append(result)
    
    # Combine results
    combined = {}
    for key in aggregation.keys():
        if key.startswith('count'):
            combined[key] = sum(r[key] for r in shard_results)
        elif key.startswith('sum'):
            combined[key] = sum(r[key] or 0 for r in shard_results)
        elif key.startswith('avg'):
            # Weighted average
            total = sum(r.get(f'{key}_sum', 0) for r in shard_results)
            count = sum(r.get(f'{key}_count', 0) for r in shard_results)
            combined[key] = total / count if count > 0 else 0
    
    return combined

# Usage
stats = aggregate_across_shards(
    Enrollment,
    {
        'total_students': Count('id'),
        'avg_grade': Avg('grade')
    },
    filters={'status': 'active'}
)
```



## Shard Management

### Adding New Shards

```python
# management/commands/add_shard.py
from django.core.management.base import BaseCommand
from django.conf import settings

class Command(BaseCommand):
    help = 'Add a new database shard'
    
    def add_arguments(self, parser):
        parser.add_argument('shard_id', type=int)
        parser.add_argument('--host', required=True)
        parser.add_argument('--port', default=5432)
    
    def handle(self, *args, **options):
        shard_id = options['shard_id']
        host = options['host']
        port = options['port']
        
        # Add to database configuration
        shard_config = {
            f'shard_{shard_id}': {
                'ENGINE': 'django.db.backends.postgresql',
                'HOST': host,
                'PORT': port,
                'NAME': 'simple_lms',
                'USER': 'lms_app',
                'PASSWORD': settings.DB_PASSWORD,
            },
            f'shard_{shard_id}_read': {
                'ENGINE': 'django.db.backends.postgresql',
                'HOST': f'{host}-read',
                'PORT': port,
                'NAME': 'simple_lms',
                'USER': 'lms_app_read',
                'PASSWORD': settings.DB_PASSWORD,
            }
        }
        
        # Run migrations on new shard
        self.stdout.write(f'Running migrations on shard {shard_id}...')
        call_command('migrate', database=f'shard_{shard_id}')
        
        # Register shard in global database
        self.stdout.write('Registering shard in global database...')
        with connections['global'].cursor() as cursor:
            cursor.execute(
                "INSERT INTO shards (id, host, port, status) VALUES (%s, %s, %s, %s)",
                [shard_id, host, port, 'active']
            )
        
        self.stdout.write(self.style.SUCCESS(f'Shard {shard_id} added successfully'))
```

### Rebalancing Shards

```python
# management/commands/rebalance_shards.py
from django.core.management.base import BaseCommand
from django.db import transaction

class Command(BaseCommand):
    help = 'Rebalance institutions across shards'
    
    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true')
    
    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        # Get current shard distribution
        shard_stats = self._get_shard_stats()
        
        # Calculate target distribution
        moves = self._calculate_rebalancing(shard_stats)
        
        if dry_run:
            self.stdout.write('Dry run - would move:')
            for move in moves:
                self.stdout.write(
                    f"  Institution {move['institution_id']} "
                    f"from shard {move['from_shard']} to {move['to_shard']}"
                )
            return
        
        # Execute moves
        for move in moves:
            self._move_institution(
                move['institution_id'],
                move['from_shard'],
                move['to_shard']
            )
        
        self.stdout.write(self.style.SUCCESS('Rebalancing complete'))
    
    def _get_shard_stats(self):
        """Get current distribution of institutions across shards."""
        with connections['global'].cursor() as cursor:
            cursor.execute("""
                SELECT shard_id, COUNT(*) as institution_count,
                       SUM(data_size_mb) as total_size_mb
                FROM institutions
                GROUP BY shard_id
            """)
            return cursor.fetchall()
    
    def _calculate_rebalancing(self, shard_stats):
        """Calculate which institutions to move."""
        # Implementation of rebalancing algorithm
        # Consider: data size, query load, geographic distribution
        pass
    
    def _move_institution(self, institution_id, from_shard, to_shard):
        """Move institution data from one shard to another."""
        self.stdout.write(f'Moving institution {institution_id}...')
        
        # 1. Copy data to new shard
        self._copy_institution_data(institution_id, from_shard, to_shard)
        
        # 2. Update institution record in global DB
        with transaction.atomic(using='global'):
            with connections['global'].cursor() as cursor:
                cursor.execute(
                    "UPDATE institutions SET shard_id = %s WHERE id = %s",
                    [to_shard, institution_id]
                )
        
        # 3. Verify data integrity
        if self._verify_data_integrity(institution_id, to_shard):
            # 4. Delete from old shard
            self._delete_institution_data(institution_id, from_shard)
            self.stdout.write(self.style.SUCCESS(f'  Moved successfully'))
        else:
            self.stdout.write(self.style.ERROR(f'  Verification failed'))
    
    def _copy_institution_data(self, institution_id, from_shard, to_shard):
        """Copy all data for an institution to new shard."""
        tables = ['users', 'courses', 'enrollments', 'assignments', 'grades']
        
        for table in tables:
            self.stdout.write(f'  Copying {table}...')
            
            # Use pg_dump and pg_restore for efficiency
            dump_cmd = (
                f"pg_dump -h shard-{from_shard} -t {table} "
                f"--data-only --column-inserts "
                f"--where='institution_id={institution_id}' simple_lms"
            )
            
            restore_cmd = f"psql -h shard-{to_shard} simple_lms"
            
            # Execute copy
            import subprocess
            p1 = subprocess.Popen(dump_cmd.split(), stdout=subprocess.PIPE)
            p2 = subprocess.Popen(restore_cmd.split(), stdin=p1.stdout)
            p1.stdout.close()
            p2.communicate()
```

### Monitoring Shard Health

```python
# core/monitoring.py
from prometheus_client import Gauge

shard_size_gauge = Gauge(
    'shard_size_bytes',
    'Size of each shard in bytes',
    ['shard_id']
)

shard_query_latency = Histogram(
    'shard_query_duration_seconds',
    'Query latency per shard',
    ['shard_id', 'operation']
)

shard_connection_count = Gauge(
    'shard_connections',
    'Active connections per shard',
    ['shard_id']
)

def monitor_shard_health():
    """Collect shard health metrics."""
    for shard_id in get_all_shard_ids():
        db_alias = f'shard_{shard_id}'
        
        # Database size
        with connections[db_alias].cursor() as cursor:
            cursor.execute("SELECT pg_database_size(current_database())")
            size = cursor.fetchone()[0]
            shard_size_gauge.labels(shard_id=shard_id).set(size)
            
            # Connection count
            cursor.execute("""
                SELECT count(*) FROM pg_stat_activity
                WHERE datname = current_database()
            """)
            conn_count = cursor.fetchone()[0]
            shard_connection_count.labels(shard_id=shard_id).set(conn_count)
```

## Data Consistency

### Distributed Transactions

```python
# core/transactions.py
from django.db import transaction, connections

class DistributedTransaction:
    """Manage transactions across multiple shards."""
    
    def __init__(self, shard_ids):
        self.shard_ids = shard_ids
        self.transactions = []
    
    def __enter__(self):
        # Begin transaction on all shards
        for shard_id in self.shard_ids:
            db_alias = f'shard_{shard_id}'
            trans = transaction.atomic(using=db_alias)
            trans.__enter__()
            self.transactions.append((db_alias, trans))
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            # Commit all transactions
            for db_alias, trans in self.transactions:
                trans.__exit__(None, None, None)
        else:
            # Rollback all transactions
            for db_alias, trans in reversed(self.transactions):
                trans.__exit__(exc_type, exc_val, exc_tb)

# Usage
with DistributedTransaction([1, 2]):
    # Operations on multiple shards
    Course.objects.using('shard_1').create(...)
    User.objects.using('shard_2').create(...)
```

### Eventual Consistency

```python
# For non-critical cross-shard data
class EventuallyConsistentCache:
    """Cache that tolerates stale data."""
    
    def __init__(self, ttl=300):
        self.ttl = ttl
    
    def get_cross_shard_data(self, key, fetch_func):
        """Get data with eventual consistency."""
        cache_key = f'cross_shard:{key}'
        
        # Try cache first
        data = cache.get(cache_key)
        if data is not None:
            return data
        
        # Fetch from all shards
        data = fetch_func()
        
        # Cache with TTL
        cache.set(cache_key, data, self.ttl)
        
        return data

# Usage
cache_manager = EventuallyConsistentCache(ttl=600)

def fetch_all_courses():
    return cross_shard_query(Course, {'status': 'active'})

courses = cache_manager.get_cross_shard_data(
    'all_active_courses',
    fetch_all_courses
)
```

## Migration Path

### Phase 1: Preparation (Weeks 1-2)
- Set up global database
- Implement database router
- Add shard_id to Institution model
- Deploy code with routing (single shard)

### Phase 2: First Shard Split (Weeks 3-4)
- Provision second shard
- Migrate 50% of institutions to new shard
- Monitor performance and fix issues

### Phase 3: Gradual Expansion (Months 2-6)
- Add shards as needed
- Rebalance institutions
- Optimize cross-shard queries

### Phase 4: Full Sharding (Month 6+)
- All institutions on appropriate shards
- Automated shard management
- Cross-shard query optimization

## Best Practices

1. **Always include institution_id in queries**
2. **Avoid cross-shard JOINs** - use application-level joins
3. **Cache shard mappings** - reduce global DB load
4. **Monitor shard balance** - prevent hotspots
5. **Plan for shard splits** - design for future growth
6. **Test failover scenarios** - ensure high availability
7. **Document shard topology** - maintain clear records

## Limitations

- Cross-shard transactions are complex
- Reporting across shards requires aggregation
- Foreign keys cannot span shards
- Rebalancing requires downtime or careful coordination
- Increased operational complexity

## Conclusion

Sharding should be a last resort after exhausting other scaling options. When implemented correctly with institution-based sharding, it provides:

- Linear scalability
- Data isolation for compliance
- Geographic distribution capability
- Reduced blast radius for failures

## References

- [Vitess - MySQL Sharding](https://vitess.io/)
- [Citus - PostgreSQL Sharding](https://www.citusdata.com/)
- [Instagram Sharding](https://instagram-engineering.com/sharding-ids-at-instagram-1cf5a71e5a5c)
- [Uber's Schemaless](https://eng.uber.com/schemaless-part-one/)
