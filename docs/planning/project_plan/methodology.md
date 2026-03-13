# Development Methodology

## Incremental Spec-Driven Development

A hybrid methodology designed for solo part-time development of compliance-heavy software.

## Core Principles

### 1. Spec-First Development

Every feature starts with a spec in `.kiro/specs/`:
- **Requirements** - What needs to be built and why
- **Design** - How it will be built (architecture, APIs, data models)
- **Tasks** - Broken down into 1-4 hour chunks

**Benefits:**
- Easy to resume after days/weeks away
- Built-in compliance documentation
- Clear stopping/starting points
- Reduces decision fatigue

### 2. Kanban Workflow

**Board Structure:**
```
Backlog → Spec → Ready → In Progress (WIP: 1-2) → Testing → Done
```

**Rules:**
- Work on maximum 1-2 items at a time
- Move items right only when complete
- No time commitments or sprints
- Pull work when you have capacity

### 3. Time-Boxed Sessions

**Session Structure:**
- **1-2 hour focused blocks** when available
- Start: Review spec/tasks, check last commit
- Work: Focus on single task
- End: Commit, update task status, note stopping point

**Weekly Patterns:**
- 2-3 sessions/week = sustainable pace
- 4-6 hours/week = realistic progress
- 15-25 hours/month = meaningful delivery

### 4. Strategic Testing

Not pure TDD, but test-smart:

**Always Test:**
- Authentication & authorization
- Data encryption/protection
- FERPA compliance features
- Security-critical paths
- API contracts

**Test When Practical:**
- Business logic
- Data transformations
- Edge cases

**Skip Testing:**
- Simple CRUD operations
- UI styling
- Prototype code

**Target:** 80% coverage overall, 100% for security/compliance

## Development Phases

### Phase Structure

Each phase follows this pattern:

1. **Planning** (1-2 weeks)
   - Write specs for phase features
   - Break into small tasks
   - Identify dependencies

2. **Implementation** (4-8 weeks)
   - Work through tasks incrementally
   - Deploy behind feature flags
   - Continuous testing

3. **Hardening** (1-2 weeks)
   - Security review
   - Accessibility audit
   - Performance testing
   - Documentation

4. **Release** (1 week)
   - Enable feature flags
   - Monitor metrics
   - Gather feedback

### Phase Transitions

Between phases:
- Take 1-2 week break or work on docs
- Review what worked/didn't
- Adjust approach for next phase
- Update roadmap

## Workflow Patterns

### Feature Development

```
1. Create spec in .kiro/specs/feature-name/
   - requirements.md
   - design.md
   - tasks.md

2. Break into tasks (1-4 hours each)

3. Implement incrementally
   - One task per session
   - Commit frequently
   - Update task status

4. Test & review
   - Run automated tests
   - Manual testing
   - Security check

5. Deploy behind feature flag

6. Enable when ready
```

### Bug Fixes

```
1. Reproduce bug
2. Write failing test
3. Fix bug
4. Verify test passes
5. Deploy immediately (if critical)
```

### Refactoring

```
1. Document why refactoring needed
2. Ensure test coverage exists
3. Refactor incrementally
4. Keep tests green
5. Deploy when stable
```

## Tools & Automation

### Required Tools

- **Git/GitHub** - Version control, issue tracking
- **GitHub Projects** - Kanban board
- **Docker/Docker Compose** - Consistent environment
- **GitHub Actions** - CI/CD automation
- **VS Code/Kiro** - Development environment

### Automation Strategy

**Automate:**
- Test execution (on every push)
- Security scanning (on every PR)
- Code quality checks (linting, formatting)
- Deployment to staging (on main branch)

**Manual:**
- Production deployments
- Security reviews
- Accessibility audits
- Architecture decisions

## Time Management

### Session Planning

**Before Each Session:**
1. Check GitHub Projects board
2. Review current spec/task
3. Pull latest code
4. Set 1-2 hour timer

**During Session:**
- Focus on single task
- Avoid scope creep
- Commit every 30-60 minutes
- Take notes on blockers

**After Session:**
- Push commits
- Update task status
- Note stopping point
- Log time (optional)

### Weekly Rhythm

**Weekday Evening (1-2 hours):**
- Implementation work
- Bug fixes
- Code reviews

**Weekend (2-4 hours):**
- Spec writing
- Architecture work
- Learning/research
- Longer implementation tasks

### Monthly Rhythm

**Week 1:** Planning & spec writing  
**Week 2-3:** Implementation  
**Week 4:** Testing, review, deployment

## Quality Gates

### Before Committing

- [ ] Code follows style guidelines (PEP 8)
- [ ] No secrets or credentials
- [ ] Tests pass locally
- [ ] Commit message follows convention

### Before Merging to Main

- [ ] All tests pass (CI)
- [ ] Security scan clean
- [ ] Code coverage maintained
- [ ] Documentation updated

### Before Production Deploy

- [ ] Security review completed
- [ ] Accessibility verified (if UI changes)
- [ ] Performance acceptable
- [ ] Rollback plan documented
- [ ] Monitoring in place

## Handling Interruptions

### After 1-2 Days Away

1. Read last commit message
2. Check task status in spec
3. Review open files
4. Continue where you left off

### After 1-2 Weeks Away

1. Review current phase goals
2. Check GitHub Projects board
3. Read recent commits
4. Run tests to verify environment
5. Pick up small task to rebuild context

### After 1+ Months Away

1. Review roadmap and priorities
2. Re-read current phase plan
3. Check for dependency updates
4. Start with documentation task
5. Ease back into coding

## Measuring Progress

### Metrics That Matter

- **Features completed** (not velocity)
- **Test coverage** (maintain 80%+)
- **Security issues** (zero tolerance)
- **Accessibility compliance** (WCAG 2.2 AA)
- **Time to resume** (after breaks)

### Metrics to Ignore

- Story points
- Velocity
- Lines of code
- Hours worked

## Adaptation

This methodology should evolve:

**Monthly:** Review what's working, adjust workflow  
**Quarterly:** Assess progress, update roadmap  
**Annually:** Major methodology review

Document changes in this file with date and rationale.

## References

- [Kanban Guide](https://www.atlassian.com/agile/kanban)
- [Spec-Driven Development](https://tom.preston-werner.com/2010/08/23/readme-driven-development.html)
- [Time-Boxing](https://www.atlassian.com/agile/project-management/timeboxing)
