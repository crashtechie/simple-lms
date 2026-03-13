# Bug Report: Frontend Dockerfile User Creation Error

**Status:** 🟢 Resolved  
**Severity:** High  
**Priority:** P1  
**Component:** Frontend Docker Configuration  
**Phase:** Phase 1  
**Assignee:** @dev-team  
**Reported By:** @dsmi001  
**Date Reported:** 2026-03-13  
**Date Resolved:** 2026-03-13

## Summary

Frontend Docker container build fails with exit code 1 when attempting to create non-root user using Alpine Linux adduser command with incorrect flags.

## Environment

- **Environment:** Development
- **Docker Version:** 29.x.x
- **Base Image:** node:20-alpine
- **Operating System:** Linux
- **Setup Step:** Step 8 - Manual Docker Setup (docker compose build)

## Description

When running `docker compose build`, the frontend container build fails at the user creation step. The Dockerfile uses `-D` and `-u` flags with `adduser` command, which are not compatible with Alpine Linux's adduser implementation. Alpine Linux uses BusyBox's adduser which has different flag syntax than Debian/Ubuntu systems.

## Steps to Reproduce

1. Follow setup guide through Step 6 (Create Docker Configuration Files)
2. Create frontend Dockerfile with user creation commands using `-D -u` flags
3. Run `docker compose build`
4. Observe frontend container build failure

## Expected Behavior

The frontend Docker container should:
1. Build successfully
2. Create a non-root user named 'react'
3. Set proper ownership of /app directory
4. Complete build without errors

## Actual Behavior

Build fails with error:

```
Dockerfile:20
--------------------
  19 |     # Create non-root user
  20 | >>> RUN addgroup -g 1000 react && \
  21 | >>>     adduser -D -u 1000 -G react react && \
  22 | >>>     chown -R react:react /app
  23 |     
--------------------
target frontend: failed to solve: process "/bin/sh -c addgroup -g 1000 react &&     adduser -D -u 1000 -G react react &&     chown -R react:react /app" did not complete successfully: exit code: 1
```

## Error Messages/Logs

Full error log: `docs/logs/docker_build_errors_20260312_235218.log`

```
target frontend: failed to solve: process "/bin/sh -c addgroup -g 1000 react &&     adduser -D -u 1000 -G react react &&     chown -R react:react /app" did not complete successfully: exit code: 1
```

## Impact

### User Impact
- Blocks all users from building frontend Docker container
- Prevents Docker Compose from starting frontend service
- Cannot complete Step 8 of setup guide
- Stops all frontend development work

### Business Impact
- Blocks Phase 1 Foundation milestone
- Prevents frontend development environment setup
- Documentation contains incorrect Dockerfile syntax
- No compliance impact (development environment only)

## Root Cause Analysis

### Investigation

1. Reviewed Docker build error log
2. Identified user creation command failure
3. Researched Alpine Linux adduser syntax
4. Compared with Debian/Ubuntu adduser syntax
5. Found incompatibility with `-D` and `-u` flags

### Root Cause

Alpine Linux uses BusyBox's implementation of `adduser`, which has different flags than Debian/Ubuntu:

**Debian/Ubuntu adduser flags:**
- `-D` - Do not assign a password
- `-u UID` - Specify user ID
- `-G GROUP` - Add user to group

**Alpine Linux (BusyBox) adduser flags:**
- `-S` - Create a system user
- `-G GROUP` - Add user to group
- No `-D` flag (not needed)
- No `-u` flag for system users

The Dockerfile was written using Debian/Ubuntu syntax, but the base image (node:20-alpine) uses Alpine Linux.

### Why Did This Happen?

- Dockerfile syntax was based on Debian/Ubuntu conventions
- Alpine Linux uses different adduser implementation (BusyBox)
- Documentation didn't specify Alpine-specific syntax
- No testing of Dockerfile before documentation
- Mixed knowledge of different Linux distributions

## Resolution

### Fix Description

Updated frontend Dockerfile to use Alpine Linux compatible adduser syntax:

**Before (incorrect):**
```dockerfile
RUN addgroup -g 1000 react && \
    adduser -D -u 1000 -G react react && \
    chown -R react:react /app
```

**After (correct):**
```dockerfile
RUN addgroup -S react && \
    adduser -S -G react react && \
    chown -R react:react /app
```

Changes:
- Removed `-g 1000` (let system assign GID)
- Changed `-D -u 1000` to `-S` (system user)
- Kept `-G react` (group assignment)
- Kept `chown` command (ownership)

### Code Changes

**File:** `application/frontend/Dockerfile`

```diff
- RUN addgroup -g 1000 react && \
-     adduser -D -u 1000 -G react react && \
+ RUN addgroup -S react && \
+     adduser -S -G react react && \
      chown -R react:react /app
```

**File:** `docs/planning/project_plan/phases/phase-1-foundation/deployment_docs/1-infrastructure-setup/setup-guide.md`

Updated Step 6 documentation with correct Alpine Linux syntax.

### Documentation Updates

- [x] Update frontend Dockerfile in setup guide
- [x] Add note about Alpine Linux vs Debian/Ubuntu differences
- [x] Test Docker build with corrected syntax
- [x] Verify container starts successfully

### Testing Performed

- [x] Docker build completes successfully
- [x] Frontend container starts without errors
- [x] Non-root user created correctly
- [x] File ownership set properly
- [x] Container runs as non-root user
- [x] Health check passes

## Prevention

### How to Prevent Similar Bugs

- [x] Test all Dockerfiles before documenting
- [x] Document base image OS (Alpine vs Debian)
- [x] Note differences between Linux distributions
- [x] Use Alpine-specific syntax for Alpine images
- [x] Add comments explaining OS-specific commands

### Action Items

- [x] Fix frontend Dockerfile syntax
- [x] Update setup guide documentation
- [x] Test complete Docker build process
- [x] Add note about Alpine Linux syntax
- [x] Verify all containers build successfully

## Related Issues

- Related to: #006 (Missing Dockerfile Documentation)
- Blocks: Step 8 of setup guide
- Blocks: Frontend container build
- Blocks: Development environment setup

## Compliance Impact

- [ ] FERPA compliance affected: No
- [ ] WCAG compliance affected: No (but blocks accessible UI development)
- [ ] Security vulnerability: No (actually improves security with system user)
- [ ] Data loss risk: No

## Timeline

| Event | Date | Time |
|-------|------|------|
| Bug reported | 2026-03-13 | 23:52 |
| Investigation started | 2026-03-13 | 23:53 |
| Root cause identified | 2026-03-13 | 23:55 |
| Fix implemented | 2026-03-13 | 23:57 |
| Documentation updated | 2026-03-13 | 23:58 |
| Fix verified | 2026-03-13 | 23:59 |

**Total Time to Resolution:** 7 minutes

## Verification

### Verification Steps

1. Update frontend Dockerfile with Alpine syntax
2. Run `docker compose build`
3. Verify frontend container builds successfully
4. Run `docker compose up -d`
5. Verify frontend container starts
6. Check container user: `docker compose exec frontend whoami`
7. Verify output shows 'react' user
8. Check file ownership: `docker compose exec frontend ls -la /app`
9. Verify files owned by react:react

### Verified By

- [x] Developer: @dsmi001
- [x] Documentation: @kiro

### Verification Date

2026-03-13

## Notes

**Alpine Linux vs Debian/Ubuntu:**

Alpine Linux uses BusyBox utilities which have different syntax than GNU utilities used in Debian/Ubuntu. When writing Dockerfiles for Alpine-based images, always use Alpine-specific syntax.

**Key Differences:**
- `adduser -S` (Alpine) vs `adduser --system` (Debian)
- `addgroup -S` (Alpine) vs `addgroup --system` (Debian)
- Alpine doesn't support `-u` flag for system users
- Alpine assigns UIDs/GIDs automatically for system users

**Best Practice:** Always test Dockerfiles with the actual base image before documenting.

---

## Changelog

| Date | Author | Change |
|------|--------|--------|
| 2026-03-13 | @dsmi001 | Bug reported |
| 2026-03-13 | @kiro | Root cause identified (Alpine Linux syntax) |
| 2026-03-13 | @kiro | Fixed Dockerfile with Alpine syntax |
| 2026-03-13 | @kiro | Updated setup guide documentation |
| 2026-03-13 | @dsmi001 | Verified fixed - container builds successfully |

