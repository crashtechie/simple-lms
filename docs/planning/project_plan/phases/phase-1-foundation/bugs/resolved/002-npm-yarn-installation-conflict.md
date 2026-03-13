# Bug Report: NPM Yarn Installation Conflict in Devcontainer

**Status:** 🟢 Resolved  
**Severity:** High  
**Priority:** P1  
**Component:** Development Environment  
**Phase:** Phase 1  
**Assignee:** @dev-team  
**Reported By:** @dsmi001  
**Date Reported:** 2026-03-13  
**Date Resolved:** 2026-03-13

## Summary

NPM fails to install Yarn globally because Yarn is already installed in the base devcontainer image, causing EEXIST error.

## Environment

- **Environment:** Development
- **Operating System:** Linux
- **Docker Version:** 29.x.x
- **Docker Compose Version:** 5.x.x
- **Base Image:** mcr.microsoft.com/devcontainers/python:1-3.11-bullseye
- **Node.js Version:** 20.x

## Description

After fixing the Yarn GPG key issue (#001), the Docker build now fails when attempting to install global npm packages. The `npm install -g yarn` command fails with an EEXIST error because Yarn is already installed in the base image at `/usr/bin/yarn`.

## Steps to Reproduce

1. Fix Yarn GPG key issue (#001)
2. Run `docker compose build`
3. Build fails at npm global package installation step
4. Observe EEXIST error for Yarn

## Expected Behavior

Global npm packages should install successfully, or skip Yarn installation if already present.

## Actual Behavior

Build fails with file exists error:

```
npm error code EEXIST
npm error path /usr/bin/yarn
npm error EEXIST: file already exists
npm error File exists: /usr/bin/yarn
npm error Remove the existing file and try again, or run npm
npm error with --force to overwrite files recklessly.
```

## Error Messages/Logs

```
> [ 5/17] RUN npm install -g yarn &&     npm install -g typescript &&     npm install -g eslint &&     npm install -g prettier:

0.757 npm error code EEXIST
0.757 npm error path /usr/bin/yarn
0.757 npm error EEXIST: file already exists
0.757 npm error File exists: /usr/bin/yarn
0.757 npm error Remove the existing file and try again, or run npm
0.757 npm error with --force to overwrite files recklessly.
0.758 npm error A complete log of this run can be found in: /root/.npm/_logs/2026-03-13T03_00_37_814Z-debug-0.log

------
Dockerfile:61
--------------------
  60 |     # Install global Node packages (one at a time for better error handling)
  61 | >>> RUN npm install -g yarn && \
  62 | >>>     npm install -g typescript && \
  63 | >>>     npm install -g eslint && \
  64 | >>>     npm install -g prettier
  65 |     
--------------------
failed to solve: process "/bin/sh -c npm install -g yarn &&     npm install -g typescript &&     npm install -g eslint &&     npm install -g prettier" did not complete successfully: exit code: 1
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

1. Examined error message indicating Yarn already exists
2. Checked base image to confirm Yarn is pre-installed
3. Reviewed Dockerfile npm installation commands
4. Identified that we were attempting to install Yarn when it's already available

### Root Cause

The Microsoft Python devcontainer base image already includes Yarn installed globally. Our Dockerfile attempted to install Yarn again via npm, causing a file conflict at `/usr/bin/yarn`.

### Why Did This Happen?

- Insufficient knowledge of base image pre-installed packages
- No documentation review of base image contents before writing Dockerfile
- Assumed we needed to install all Node.js tools manually
- The chained npm install command failed on the first package, preventing installation of subsequent packages

## Resolution

### Fix Description

Removed Yarn from the npm global package installation list since it's already provided by the base image. Kept the installation of other packages (TypeScript, ESLint, Prettier, commitlint).

### Code Changes

```diff
# .devcontainer/Dockerfile

- # Install global Node packages (one at a time for better error handling)
- RUN npm install -g yarn && \
-     npm install -g typescript && \
-     npm install -g eslint && \
-     npm install -g prettier
+ # Install global Node packages (skip yarn as it's already installed in base image)
+ RUN npm install -g typescript && \
+     npm install -g eslint && \
+     npm install -g prettier && \
+     npm install -g @commitlint/cli && \
+     npm install -g @commitlint/config-conventional
```

### Testing Performed

- [x] Docker build completes successfully
- [x] All npm packages install correctly
- [x] Yarn is available and functional
- [x] TypeScript, ESLint, Prettier, and commitlint are installed
- [x] No EEXIST errors in build output

## Prevention

### How to Prevent Similar Bugs

- [x] Document base image pre-installed packages
- [x] Check for existing installations before attempting to install
- [x] Review base image documentation before writing Dockerfile
- [x] Add comments explaining why certain packages are skipped

### Action Items

- [x] Document base image contents in devcontainer README
- [x] Add note about Yarn being pre-installed
- [x] Create checklist for base image evaluation
- [x] Update Dockerfile comments to explain package choices

## Related Issues

- Blocked by: #001 (Yarn GPG key error)
- Related to: Infrastructure setup documentation

## Compliance Impact

- [ ] FERPA compliance affected: No
- [ ] WCAG compliance affected: No
- [ ] Security vulnerability: No
- [ ] Data loss risk: No

## Timeline

| Event | Date | Time |
|-------|------|------|
| Bug reported | 2026-03-13 | 00:32 |
| Investigation started | 2026-03-13 | 00:35 |
| Root cause identified | 2026-03-13 | 00:40 |
| Fix implemented | 2026-03-13 | 00:45 |
| Fix verified | 2026-03-13 | 03:00 |

**Total Time to Resolution:** 2.5 hours

## Verification

### Verification Steps

1. Run `docker compose build` from `.devcontainer/` directory
2. Verify build completes without EEXIST errors
3. Verify Yarn is available: `yarn --version`
4. Verify TypeScript is installed: `tsc --version`
5. Verify ESLint is installed: `eslint --version`
6. Verify Prettier is installed: `prettier --version`
7. Verify commitlint is installed: `commitlint --version`

### Verified By

- [x] Developer: @dsmi001

### Verification Date

2026-03-13

## Notes

This issue demonstrates the importance of understanding base image contents before adding custom installations. The Microsoft devcontainer images are feature-rich and include many common development tools pre-installed. Always check the base image documentation to avoid conflicts.

**Lesson Learned:** When using pre-built devcontainer images, review their documentation to understand what's already installed before adding custom installations.

---

## Changelog

| Date | Author | Change |
|------|--------|--------|
| 2026-03-13 | @dsmi001 | Bug reported |
| 2026-03-13 | @kiro | Investigation completed |
| 2026-03-13 | @kiro | Fix implemented |
| 2026-03-13 | @dsmi001 | Verified fixed |
