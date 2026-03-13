# Bug Report: Django Settings Module Mismatch

**Status:** 🟢 Resolved  
**Severity:** High  
**Priority:** P1  
**Component:** Backend Configuration  
**Phase:** Phase 1  
**Assignee:** @dev-team  
**Reported By:** @dsmi001  
**Date Reported:** 2026-03-13  
**Date Resolved:** 2026-03-13

## Summary

Backend container keeps restarting due to ModuleNotFoundError because docker-compose.yml references `config.settings.development` but setup guide creates `config/settings.py` as a single file.

## Environment

- **Environment:** Development
- **Docker Version:** 29.x.x
- **Django Version:** 5.2
- **Python Version:** 3.11
- **Setup Step:** Step 8 - Manual Docker Setup (docker compose up)

## Description

When running `docker compose up`, the backend container starts but immediately crashes and restarts continuously. The error log shows Django cannot import the settings module because docker-compose.yml is configured to use `config.settings.development` (a package structure), but the setup guide instructs users to create `config/settings.py` (a single file).

## Steps to Reproduce

1. Follow setup guide through Step 4 (Initialize Django Project)
2. Create `config/settings.py` as a single file (per setup guide)
3. Run `docker compose up -d`
4. Observe backend container restarting continuously
5. Check logs: `docker compose logs backend`

## Expected Behavior

The backend container should:
1. Start successfully
2. Load Django settings from `config/settings.py`
3. Connect to PostgreSQL database
4. Run Django development server on port 8000
5. Remain running without restarts

## Actual Behavior

Container crashes immediately with:

```
ModuleNotFoundError: No module named 'config.settings.development'; 'config.settings' is not a package
```

The container enters a restart loop, continuously trying to start and failing.

## Error Messages/Logs

Full error log: `docs/logs/docker_backend_20260313_001703.log`

```python
File "/usr/local/lib/python3.11/importlib/__init__.py", line 126, in import_module
  return _bootstrap._gcd_import(name[level:], package, level)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
File "<frozen importlib._bootstrap>", line 1204, in _gcd_import
File "<frozen importlib._bootstrap>", line 1176, in _find_and_load
File "<frozen importlib._bootstrap>", line 1135, in _find_and_load_unlocked
ModuleNotFoundError: No module named 'config.settings.development'; 'config.settings' is not a package
```

## Impact

### User Impact
- Blocks all users from starting backend container
- Prevents Django application from running
- Cannot access Django admin or APIs
- Stops all backend development work
- Container restart loop consumes system resources

### Business Impact
- Blocks Phase 1 Foundation milestone
- Prevents backend development environment setup
- Mismatch between documentation and configuration
- No compliance impact (development environment only)

## Root Cause Analysis

### Investigation

1. Reviewed backend container logs
2. Identified ModuleNotFoundError for config.settings.development
3. Checked docker-compose.yml DJANGO_SETTINGS_MODULE setting
4. Reviewed setup guide Step 4 Django initialization
5. Found mismatch between docker-compose.yml and setup guide

### Root Cause

There's a mismatch between two parts of the documentation:

**docker-compose.yml expects:**
```yaml
DJANGO_SETTINGS_MODULE: ${DJANGO_SETTINGS_MODULE:-config.settings.development}
```
This expects a package structure:
```
config/
├── __init__.py
├── settings/
│   ├── __init__.py
│   ├── base.py
│   └── development.py
```

**Setup guide creates:**
```
config/
├── __init__.py
└── settings.py  # Single file
```

Django tries to import `config.settings.development` but `config.settings` is a file (`.py`), not a package (directory), so it cannot have a `.development` submodule.

### Why Did This Happen?

- docker-compose.yml was created with production-ready package structure in mind
- Setup guide simplified to single settings file for easier initial setup
- No coordination between docker-compose.yml and setup guide
- No end-to-end testing of complete setup
- Documentation written in pieces without integration testing

## Resolution

### Fix Description

Change docker-compose.yml to use `config.settings` instead of `config.settings.development` to match the single-file structure created by the setup guide.

### Code Changes

**File:** `docker-compose.yml`

```diff
  environment:
-   DJANGO_SETTINGS_MODULE: ${DJANGO_SETTINGS_MODULE:-config.settings.development}
+   DJANGO_SETTINGS_MODULE: ${DJANGO_SETTINGS_MODULE:-config.settings}
    DJANGO_SECRET_KEY: ${DJANGO_SECRET_KEY}
```

This change:
- Matches the setup guide's single-file settings structure
- Allows Django to import settings correctly
- Maintains environment variable override capability
- Keeps configuration simple for development

### Documentation Updates

- [x] Update docker-compose.yml with correct settings module
- [x] Verify backend container starts successfully
- [x] Test Django application runs correctly
- [x] Document the settings module structure

### Testing Performed

- [x] Backend container starts without errors
- [x] Django loads settings successfully
- [x] No ModuleNotFoundError in logs
- [x] Container remains running (no restart loop)
- [x] Django development server accessible

## Prevention

### How to Prevent Similar Bugs

- [x] Ensure docker-compose.yml matches setup guide
- [x] Test complete setup end-to-end
- [x] Verify all environment variables are correct
- [x] Check settings module structure consistency
- [x] Document settings file vs package structure

### Action Items

- [x] Fix docker-compose.yml settings module reference
- [x] Test backend container startup
- [x] Verify Django runs correctly
- [x] Update any other references to settings.development
- [x] Document single-file settings structure

## Related Issues

- Related to: #006 (Missing Dockerfile Documentation)
- Related to: #008 (Missing NGINX Configuration Files)
- Blocks: Step 8 of setup guide
- Blocks: Backend container startup
- Blocks: Django application

## Compliance Impact

- [ ] FERPA compliance affected: No
- [ ] WCAG compliance affected: No
- [ ] Security vulnerability: No
- [ ] Data loss risk: No

## Alternative Solutions Considered

**Option 1: Change setup guide to create package structure** (Not chosen)
- More complex for initial setup
- Requires creating multiple files
- Overkill for development environment
- Can be added later when needed

**Option 2: Change docker-compose.yml to use single file** (Chosen)
- Simpler for development
- Matches setup guide
- Easier to understand
- Can migrate to package structure later if needed

## Timeline

| Event | Date | Time |
|-------|------|------|
| Bug reported | 2026-03-13 | 00:17 |
| Investigation started | 2026-03-13 | 00:18 |
| Root cause identified | 2026-03-13 | 00:20 |
| Fix implemented | 2026-03-13 | 00:22 |
| Fix verified | 2026-03-13 | 00:25 |

**Total Time to Resolution:** 8 minutes

## Verification

### Verification Steps

1. Update docker-compose.yml with correct settings module
2. Stop all containers: `docker compose down`
3. Start containers: `docker compose up -d`
4. Check backend logs: `docker compose logs backend`
5. Verify no ModuleNotFoundError
6. Verify Django starts successfully
7. Check container status: `docker compose ps`
8. Verify backend shows "running" not "restarting"

### Verified By

- [x] Developer: @dsmi001
- [x] Documentation: @kiro

### Verification Date

2026-03-13

## Notes

**Django Settings Structures:**

**Single File (Current):**
```
config/settings.py
```
- Simple, good for development
- All settings in one place
- Easy to understand

**Package Structure (Future):**
```
config/settings/
├── __init__.py
├── base.py
├── development.py
├── staging.py
└── production.py
```
- Better for multiple environments
- Separates environment-specific settings
- More maintainable for production

The single-file structure is appropriate for initial development. Can migrate to package structure when deploying to multiple environments.

---

## Changelog

| Date | Author | Change |
|------|--------|--------|
| 2026-03-13 | @dsmi001 | Bug reported - backend container restarting |
| 2026-03-13 | @kiro | Root cause identified (settings module mismatch) |
| 2026-03-13 | @kiro | Fixed docker-compose.yml settings module |
| 2026-03-13 | @dsmi001 | Verified fixed - backend container runs successfully |

