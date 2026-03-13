# Daily Workflow Guide

## Quick Reference

**Starting a session:** Review board → Pull code → Check spec → Start timer  
**During session:** Focus on one task → Commit often → Update status  
**Ending session:** Push code → Update board → Note stopping point

## Session Workflow

### Before You Start (5 minutes)

1. **Check GitHub Projects Board**
   - What's in "In Progress"?
   - What's next in "Ready"?
   - Any blockers?

2. **Review Current Work**
   - Read last commit message
   - Check spec file for current task
   - Review any notes from last session

3. **Prepare Environment**
   ```bash
   cd ~/Documents/projects/simple-lms
   git pull origin main
   docker-compose up -d
   ```

4. **Set Timer**
   - 1-2 hour focused block
   - Disable notifications
   - Close unnecessary tabs

### During Session (1-2 hours)

#### Working on a Task

1. **Update Task Status**
   - Move card to "In Progress" on board
   - Update task in spec file if using specs

2. **Focus on Single Task**
   - Resist urge to fix other things
   - Take notes on other issues for later
   - Stay in scope

3. **Commit Frequently**
   ```bash
   # Every 30-60 minutes or logical checkpoint
   git add .
   git commit -m "feat(auth): implement JWT token generation"
   ```

4. **Run Tests Regularly**
   ```bash
   # Backend
   docker-compose exec backend python manage.py test
   
   # Frontend
   docker-compose exec frontend npm test
   ```

5. **Take Notes**
   - Blockers encountered
   - Questions to research
   - Ideas for future
   - Stopping point for next time

### End of Session (5 minutes)

1. **Final Commit & Push**
   ```bash
   git add .
   git commit -m "wip: stopping point - token validation next"
   git push origin feature/jwt-auth
   ```

2. **Update Board**
   - Move completed tasks to "Testing" or "Done"
   - Add any new tasks discovered
   - Update task notes with stopping point

3. **Log Session (Optional)**
   - Time spent
   - What accomplished
   - What's next
   - Any blockers

4. **Clean Shutdown**
   ```bash
   docker-compose down
   ```

## Task Types & Workflows

### New Feature

```
1. Create spec in .kiro/specs/feature-name/
   - requirements.md
   - design.md  
   - tasks.md

2. Create feature branch
   git checkout -b feature/feature-name

3. Break into small tasks (1-4 hours each)

4. Implement task by task
   - Write test (if applicable)
   - Implement feature
   - Verify test passes
   - Commit

5. Create PR when feature complete
   - All tests pass
   - Documentation updated
   - Ready for review

6. Deploy behind feature flag

7. Enable flag when ready
```

### Bug Fix

```
1. Create issue with reproduction steps

2. Create fix branch
   git checkout -b fix/bug-description

3. Write failing test that reproduces bug

4. Fix the bug

5. Verify test now passes

6. Run full test suite

7. Commit and push
   git commit -m "fix(auth): prevent token expiration race condition"

8. Create PR

9. Deploy immediately if critical
```

### Refactoring

```
1. Document why refactoring needed

2. Ensure test coverage exists
   - If not, write tests first

3. Create refactor branch
   git checkout -b refactor/component-name

4. Refactor incrementally
   - Small changes
   - Keep tests green
   - Commit frequently

5. Verify all tests still pass

6. Create PR

7. Deploy when stable
```

### Spec Writing

```
1. Create spec directory
   mkdir -p .kiro/specs/feature-name

2. Write requirements.md
   - User stories
   - Acceptance criteria
   - Compliance requirements

3. Write design.md
   - Architecture
   - API design
   - Data models
   - Security considerations

4. Write tasks.md
   - Break into 1-4 hour tasks
   - Identify dependencies
   - Estimate effort

5. Review and refine

6. Move to "Ready" on board
```

## Git Workflow

### Branch Strategy

```
main (production)
  ├── feature/feature-name
  ├── fix/bug-description
  └── refactor/component-name
```

**Rules:**
- `main` is always deployable
- Feature branches for new work
- Merge via PR only
- Delete branches after merge

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Formatting
- `refactor`: Code restructuring
- `test`: Adding tests
- `chore`: Maintenance
- `security`: Security fix

**Examples:**
```
feat(auth): add JWT token generation

Implement JWT token creation with 1-hour expiration
and UUID tracking for audit purposes.

Closes #123
```

```
fix(api): prevent SQL injection in course search

Add parameterized queries and input validation.

Security: CVE-2026-XXXX
```

### Pull Request Process

1. **Create PR**
   - Descriptive title
   - Link to issue/spec
   - Summary of changes
   - Testing performed

2. **Automated Checks**
   - Tests pass
   - Security scan clean
   - Code coverage maintained
   - Linting passes

3. **Self-Review**
   - Review your own code first
   - Check for secrets/credentials
   - Verify documentation updated

4. **Merge**
   - Squash commits if messy
   - Delete branch after merge

## Testing Workflow

### Running Tests

```bash
# All backend tests
docker-compose exec backend python manage.py test

# Specific test file
docker-compose exec backend python manage.py test app.tests.test_auth

# With coverage
docker-compose exec backend coverage run --source='.' manage.py test
docker-compose exec backend coverage report

# Frontend tests
docker-compose exec frontend npm test

# Frontend coverage
docker-compose exec frontend npm test -- --coverage
```

### Writing Tests

**Test Structure:**
```python
def test_feature_scenario_expected_result():
    # Arrange - Set up test data
    user = create_test_user()
    
    # Act - Perform action
    result = authenticate_user(user.email, "password")
    
    # Assert - Verify result
    assert result.is_authenticated
    assert result.token is not None
```

**Test Naming:**
- Descriptive names
- Pattern: `test_<feature>_<scenario>_<expected>`
- Example: `test_login_with_invalid_password_returns_401`

## Debugging Workflow

### When Something Breaks

1. **Reproduce the Issue**
   - Minimal reproduction steps
   - Document environment
   - Check logs

2. **Isolate the Problem**
   - Binary search (comment out code)
   - Check recent changes
   - Review related code

3. **Check Logs**
   ```bash
   # Backend logs
   docker-compose logs backend
   
   # Database logs
   docker-compose logs database
   
   # All logs
   docker-compose logs -f
   ```

4. **Use Debugger**
   - Set breakpoints
   - Inspect variables
   - Step through code

5. **Write Failing Test**
   - Reproduces the bug
   - Will pass when fixed

6. **Fix and Verify**
   - Make minimal change
   - Test passes
   - No regressions

## Code Review Workflow

### Reviewing Your Own Code

Before creating PR:

1. **Read Through Changes**
   ```bash
   git diff main
   ```

2. **Check for Issues**
   - [ ] No secrets or credentials
   - [ ] No commented-out code
   - [ ] No debug statements
   - [ ] No TODO comments (create issues instead)
   - [ ] Consistent formatting
   - [ ] Clear variable names

3. **Verify Tests**
   - [ ] All tests pass
   - [ ] New tests added
   - [ ] Coverage maintained

4. **Update Documentation**
   - [ ] README updated if needed
   - [ ] API docs updated
   - [ ] Spec updated
   - [ ] CHANGELOG.md entry

## Deployment Workflow

### Deploying to Staging

```bash
# Merge to main triggers automatic deployment
git checkout main
git merge feature/feature-name
git push origin main

# Monitor deployment
# Check GitHub Actions
# Verify staging environment
```

### Deploying to Production

```bash
# Manual process (for now)
# 1. Verify staging works
# 2. Create release tag
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0

# 3. Deploy to production
# 4. Monitor metrics
# 5. Verify functionality
```

## Weekly Workflow

### Monday (or first session of week)

1. **Review Last Week**
   - What got done?
   - What didn't?
   - Any blockers?

2. **Plan This Week**
   - Check roadmap
   - Review priorities
   - Select tasks for week

3. **Update Board**
   - Move completed items
   - Add new items
   - Prioritize backlog

### Friday (or last session of week)

1. **Wrap Up Work**
   - Commit all changes
   - Update task status
   - Note stopping points

2. **Review Progress**
   - What accomplished?
   - What learned?
   - What's next?

3. **Plan Next Week**
   - Identify next tasks
   - Note any blockers
   - Update roadmap if needed

## Monthly Workflow

### End of Month

1. **Review Progress**
   - Features completed
   - Tests written
   - Coverage maintained
   - Roadmap progress

2. **Update Documentation**
   - Roadmap status
   - Architecture docs
   - API documentation

3. **Plan Next Month**
   - Select next milestone
   - Break into tasks
   - Update priorities

4. **Maintenance**
   - Update dependencies
   - Review security alerts
   - Clean up branches
   - Archive old issues

## Tools & Commands

### Essential Commands

```bash
# Start environment
docker-compose up -d

# Stop environment
docker-compose down

# View logs
docker-compose logs -f [service]

# Run tests
docker-compose exec backend python manage.py test
docker-compose exec frontend npm test

# Database migrations
docker-compose exec backend python manage.py makemigrations
docker-compose exec backend python manage.py migrate

# Django shell
docker-compose exec backend python manage.py shell

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Rebuild containers
docker-compose build

# Clean up
docker-compose down -v  # Remove volumes
docker system prune     # Clean up Docker
```

### Useful Git Commands

```bash
# Check status
git status

# View changes
git diff

# View commit history
git log --oneline --graph

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Discard local changes
git checkout -- .

# Update from main
git checkout main
git pull origin main
git checkout feature/branch
git rebase main

# Stash changes
git stash
git stash pop
```

## Troubleshooting

### Common Issues

**Docker containers won't start:**
```bash
docker-compose down
docker-compose build
docker-compose up
```

**Database issues:**
```bash
# Reset database
docker-compose down -v
docker-compose up -d
docker-compose exec backend python manage.py migrate
```

**Port conflicts:**
```bash
# Check what's using port
lsof -i :8000
# Kill process or change port in docker-compose.yml
```

**Tests failing:**
```bash
# Run specific test
docker-compose exec backend python manage.py test app.tests.test_file

# Check test database
docker-compose exec backend python manage.py test --keepdb

# Verbose output
docker-compose exec backend python manage.py test --verbosity=2
```

## Tips for Success

1. **Start small** - Pick the smallest task possible
2. **Commit often** - Every 30-60 minutes
3. **Test continuously** - Don't wait until the end
4. **Take breaks** - Step away every hour
5. **Document as you go** - Don't leave it for later
6. **Ask for help** - Use GitHub issues, Stack Overflow
7. **Celebrate wins** - Acknowledge progress
8. **Be patient** - Progress compounds over time

## Remember

> "The secret to getting ahead is getting started. The secret to getting started is breaking your complex overwhelming tasks into small manageable tasks, and then starting on the first one." - Mark Twain

Focus on one task at a time. Make progress every session. Ship frequently.
