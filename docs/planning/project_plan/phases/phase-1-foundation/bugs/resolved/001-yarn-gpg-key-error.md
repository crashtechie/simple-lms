# Bug Report: Yarn GPG Key Error in Devcontainer Build

**Status:** 🟢 Resolved  
**Severity:** High  
**Priority:** P1  
**Component:** Development Environment  
**Phase:** Phase 1  
**Assignee:** @dev-team  
**Reported By:** @dsmi001  
**Date Reported:** 2026-03-12  
**Date Resolved:** 2026-03-13

## Summary

Docker Compose build fails with Yarn repository GPG key verification error during devcontainer image build.

## Environment

- **Environment:** Development
- **Operating System:** Linux
- **Docker Version:** 29.x.x
- **Docker Compose Version:** 5.x.x
- **Base Image:** mcr.microsoft.com/devcontainers/python:1-3.11-bullseye

## Description

When attempting to build the devcontainer using `docker compose build`, the build process fails during the `apt-get update` step with a GPG key verification error for the Yarn repository.

## Steps to Reproduce

1. Clone the repository
2. Navigate to project root
3. Run `docker compose build` in `.devcontainer/` directory
4. Observe build failure at apt-get update step

## Expected Behavior

Docker image should build successfully without GPG key errors.

## Actual Behavior

Build fails with the following error:

```
The repository 'https://dl.yarnpkg.com/debian stable InRelease' is not signed
GPG error: NO_PUBKEY 62D54FD4003F6525
Exit code: 100
```

## Error Messages/Logs

```
#6 6.246 Err:7 https://dl.yarnpkg.com/debian stable InRelease
#6 6.246   The following signatures couldn't be verified because the public key is not available: NO_PUBKEY 62D54FD4003F6525
#6 6.246 Reading package lists...
#6 6.246 W: GPG error: https://dl.yarnpkg.com/debian stable InRelease: The following signatures couldn't be verified because the public key is not available: NO_PUBKEY 62D54FD4003F6525
#6 6.246 E: The repository 'https://dl.yarnpkg.com/debian stable InRelease' is not signed.
```

## Impact

### User Impact
- Blocks all developers from setting up local development environment
- Prevents use of VS Code Dev Containers
- Stops Phase 1 infrastructure setup progress

### Business Impact
- Blocks Phase 1 Foundation milestone
- Prevents any development work from starting
- No compliance impact (development environment only)

## Root Cause Analysis

### Investigation

1. Examined Dockerfile to identify where Yarn repository is added
2. Checked base image documentation
3. Discovered Microsoft's Python devcontainer base image includes Yarn repository configuration
4. GPG key for Yarn repository is missing or invalid in the base image

### Root Cause

The Microsoft Python devcontainer base image (`mcr.microsoft.com/devcontainers/python:1-3.11-bullseye`) includes a Yarn apt repository configuration in `/etc/apt/sources.list.d/yarn.list`, but the corresponding GPG key is not properly installed or has expired.

### Why Did This Happen?

- Base image includes Yarn repository without valid GPG key
- We were planning to install Yarn via npm anyway, making the apt repository unnecessary
- No validation of base image repository configurations before use

## Resolution

### Fix Description

Removed the Yarn apt repository configuration before running `apt-get update` since we install Yarn via npm instead.

### Code Changes

```diff
# .devcontainer/Dockerfile

ENV DEBIAN_FRONTEND=noninteractive

+ # Remove Yarn repository if it exists (we'll install via npm instead)
+ RUN rm -f /etc/apt/sources.list.d/yarn.list

# Configure apt and install packages
RUN apt-get update \
```

Also removed obsolete `version` field from `docker-compose.yml`:

```diff
- version: '3.8'
-
services:
```

### Testing Performed

- [x] Docker build completes successfully
- [x] All apt packages install correctly
- [x] Yarn is available via npm installation
- [x] No GPG key errors in build output

## Prevention

### How to Prevent Similar Bugs

- [x] Document base image quirks and workarounds
- [x] Add validation step for base image repository configurations
- [x] Prefer npm/pip installations over apt when possible
- [x] Test Docker builds in CI/CD pipeline

### Action Items

- [x] Update devcontainer documentation with base image notes
- [x] Add Docker build test to pre-commit checks (future)
- [x] Document decision to use npm for global Node packages

## Related Issues

- Related to: #002 (npm package installation conflicts)

## Compliance Impact

- [ ] FERPA compliance affected: No
- [ ] WCAG compliance affected: No
- [ ] Security vulnerability: No
- [ ] Data loss risk: No

## Timeline

| Event | Date | Time |
|-------|------|------|
| Bug reported | 2026-03-12 | 20:30 |
| Investigation started | 2026-03-12 | 20:35 |
| Root cause identified | 2026-03-12 | 20:45 |
| Fix implemented | 2026-03-12 | 20:50 |
| Fix verified | 2026-03-13 | 00:30 |

**Total Time to Resolution:** 4 hours

## Verification

### Verification Steps

1. Run `docker compose build` from `.devcontainer/` directory
2. Verify build completes without GPG errors
3. Verify Yarn is installed and accessible
4. Verify all other packages install correctly

### Verified By

- [x] Developer: @dsmi001

### Verification Date

2026-03-13

## Notes

This issue highlights the importance of understanding base image configurations and testing Docker builds early in the development process. The fix is minimal and doesn't affect functionality since we were already planning to install Yarn via npm.

---

## Changelog

| Date | Author | Change |
|------|--------|--------|
| 2026-03-12 | @dsmi001 | Bug reported |
| 2026-03-12 | @kiro | Investigation completed |
| 2026-03-12 | @kiro | Fix implemented |
| 2026-03-13 | @dsmi001 | Verified fixed |
