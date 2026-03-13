# Bug Report: collectstatic Permission Denied

**Bug ID:** 010  
**Status:** Resolved  
**Severity:** Medium  
**Date Reported:** 2026-03-13  
**Date Resolved:** 2026-03-13  
**Reported By:** System  
**Assigned To:** Development Team

## Summary

The `python manage.py collectstatic` command failed with a `PermissionError` when trying to create the `/app/staticfiles/admin` directory inside the Docker container.

## Environment

- **OS:** Linux
- **Docker Version:** 29.x.x
- **Python Version:** 3.11
- **Django Version:** 5.2

## Steps to Reproduce

1. Build and start the backend container
2. Run: `docker compose exec backend python manage.py collectstatic --noinput`
3. Observe the permission error

## Expected Behavior

The `collectstatic` command should successfully collect all static files into the `/app/staticfiles` directory without permission errors.

## Actual Behavior

```
PermissionError: [Errno 13] Permission denied: '/app/staticfiles/admin'
```

The command failed because:
1. The `static`, `staticfiles`, and `media` directories didn't exist when the Dockerfile ran
2. The directories were created at runtime by root, not by the django user
3. The non-root `django` user couldn't write to these directories

## Root Cause

The Dockerfile created a non-root `django` user and set ownership of `/app` before the necessary directories existed. When Django tried to create these directories at runtime, they were created with root ownership, preventing the django user from writing to them.

## Solution

### 1. Updated Dockerfile

Modified `application/backend/Dockerfile` to explicitly create the required directories with proper ownership:

```dockerfile
# Create non-root user and necessary directories
RUN useradd -m -u 1000 django && \
    mkdir -p /app/static /app/staticfiles /app/media && \
    chown -R django:django /app
```

### 2. Updated Django Settings

Modified `application/backend/config/settings.py` to conditionally include `STATICFILES_DIRS`:

```python
# Only include static directory if it exists and has files
# In development, this directory may be empty
if (BASE_DIR / "static").exists():
    STATICFILES_DIRS = [
        BASE_DIR / "static",
    ]
```

This prevents Django from warning about a non-existent static directory.

### 3. Container Recreation

After rebuilding the image, the container must be recreated (not just restarted):

```bash
docker compose build backend
docker compose up -d --force-recreate backend
```

## Verification

After applying the fix:

```bash
$ docker compose exec backend ls -la /app/ | grep -E "static|media"
drwxr-xr-x 2 django django 4096 Mar 13 05:40 media
drwxr-xr-x 2 django django 4096 Mar 13 05:40 staticfiles

$ docker compose exec backend python manage.py collectstatic --noinput
127 static files copied to '/app/staticfiles'.

$ docker compose exec backend python manage.py check
System check identified no issues (0 silenced).
```

## Files Modified

1. `application/backend/Dockerfile` - Added directory creation with proper ownership
2. `application/backend/config/settings.py` - Made STATICFILES_DIRS conditional

## Prevention

To prevent similar issues in the future:

1. Always create directories that will be written to by the application user in the Dockerfile
2. Ensure proper ownership is set before switching to a non-root user
3. Use `docker compose up -d --force-recreate` after rebuilding images to ensure changes take effect
4. Test file system operations (like collectstatic) as part of the setup verification

## Related Issues

- Similar to bug #008 (missing NGINX configuration files) - both involved missing directories/files
- Related to Docker best practices for non-root users

## Impact

- **Before Fix:** Setup guide Step 10 failed, blocking development environment setup
- **After Fix:** All Django management commands work correctly with proper permissions

## Lessons Learned

1. When using non-root users in Docker, explicitly create all directories that the application will write to
2. Container restart (`docker compose restart`) doesn't pick up new images - use `--force-recreate`
3. File system permissions in containers need careful attention during Dockerfile creation

## References

- Docker best practices: https://docs.docker.com/develop/develop-images/dockerfile_best-practices/
- Django static files: https://docs.djangoproject.com/en/5.2/howto/static-files/
- Setup guide: `docs/planning/project_plan/phases/phase-1-foundation/deployment_docs/1-infrastructure-setup/setup-guide.md`

---

**Resolution Notes:** Fixed by updating Dockerfile to create directories with proper ownership before switching to non-root user. Verified that collectstatic and other Django commands now work correctly.
