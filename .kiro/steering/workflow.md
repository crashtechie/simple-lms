# Development Workflow

## Methodology

Simple LMS follows **Incremental Spec-Driven Development** - a hybrid approach designed for solo part-time development:

- Kanban workflow (no sprint commitments)
- Spec-driven development (clear documentation)
- Time-boxed sessions (1-2 hour focused blocks)
- Test-first for critical security/compliance features

## Development Phases

The project is organized into 4 phases:

1. **Phase 1: Foundation** (10-14 weeks) - Infrastructure and authentication
2. **Phase 2: Core Features** (17-23 weeks) - Essential LMS functionality
3. **Phase 3: Advanced Features** (22-28 weeks) - SSO, content delivery, APIs
4. **Phase 4: Production Ready** (12-17 weeks) - Performance, security, launch

## Project Planning Location

All planning documents are in: `docs/planning/project_plan/`

Key documents:
- `methodology.md` - Development approach details
- `roadmap.md` - Timeline and milestones
- `priorities.md` - Priority framework
- `workflow.md` - Daily workflow guide
- `phases/` - Phase-specific plans and tracking

## Spec-Driven Development

Before implementing any feature:

1. Create spec in `.kiro/specs/feature-name/`
   - `requirements.md` - What and why
   - `design.md` - How (architecture, APIs, data models)
   - `tasks.md` - Broken into 1-4 hour chunks

2. Implement incrementally
3. Test thoroughly
4. Deploy behind feature flags

## Session Workflow

### Before Session (5 min)
- Check GitHub Projects board
- Review current spec/task
- Pull latest code
- Set 1-2 hour timer

### During Session (1-2 hours)
- Focus on single task
- Commit every 30-60 minutes
- Run tests regularly
- Take notes on blockers

### After Session (5 min)
- Push commits
- Update task status
- Note stopping point
- Clean shutdown

## Documentation Templates

Standardized templates available in `docs/planning/project_plan/templates/`:

- `FEATURE_TEMPLATE.md` - Feature specifications
- `BUG_TEMPLATE.md` - Bug reports and tracking
- `WIKI_TEMPLATE.md` - Wiki documentation
- `TIMESHEET_TEMPLATE.md` - Time tracking

## Phase Organization

Each phase has subdirectories for:
- `features/` - Feature specifications
- `bugs/` - Bug tracking and resolution
- `deployment_docs/` - Deployment guides and runbooks
- `retrospectives/` - Lessons learned
- `templates/` - Phase-specific templates

## Time Management

**Recommended:** 4-6 hours/week
- 2-3 sessions per week
- 1-2 hours per session
- Sustainable pace for part-time work

**Time Allocation:**
- Security & Compliance: 30%
- Core Features: 40%
- Technical Debt: 15%
- Bug Fixes: 10%
- Learning & Planning: 5%

## Priority Framework

Use this hierarchy for decisions:

1. **P0: Critical** - Security, FERPA, WCAG, production outages
2. **P1: High** - Core features, major bugs, compliance enhancements
3. **P2: Medium** - Feature enhancements, minor bugs, technical debt
4. **P3: Low** - Nice-to-haves, optimizations, cosmetic issues

## Git Workflow

**Branch Strategy:**
- `main` - Always deployable
- `feature/feature-name` - New features
- `fix/bug-description` - Bug fixes
- `refactor/component-name` - Refactoring

**Commit Message Format:**
```
<type>(<scope>): <subject>

<body>

<footer>
```

Types: feat, fix, docs, style, refactor, test, chore, security

## Testing Strategy

**Always Test:**
- Authentication & authorization
- Data encryption/protection
- FERPA compliance features
- Security-critical paths
- API contracts

**Usually Test:**
- Business logic
- Data transformations
- Edge cases

**Target:** 80% overall coverage, 100% for security/compliance

## Deployment

**Feature Flags:**
- Deploy with flags disabled
- Enable gradually (10% → 25% → 50% → 100%)
- Monitor metrics
- Rollback if issues

**Environments:**
- Development (local Docker)
- Staging (automated deployment)
- Production (manual deployment)

## When to Create Specs

Create specs for:
- All new features
- Major refactoring
- Architecture changes
- API changes
- Security enhancements

Skip specs for:
- Simple bug fixes
- Documentation updates
- Minor UI tweaks
- Configuration changes

## Handling Interruptions

**After 1-2 days away:**
- Read last commit message
- Check task status
- Continue where you left off

**After 1-2 weeks away:**
- Review current phase goals
- Check GitHub Projects board
- Read recent commits
- Pick up small task to rebuild context

**After 1+ months away:**
- Review roadmap
- Re-read current phase plan
- Start with documentation task
- Ease back into coding

## Success Metrics

Track what matters:
- Features completed
- Test coverage (maintain 80%+)
- Security issues (zero tolerance)
- Accessibility compliance (WCAG 2.2 AA)
- Time to resume after breaks

Ignore:
- Story points
- Velocity
- Lines of code
- Hours worked

## Key Principles

- **Security First** - No compromises
- **Compliance Always** - FERPA and WCAG from day one
- **Incremental Delivery** - Ship small, working pieces
- **Sustainable Pace** - 4-6 hours/week average
- **Quality Over Speed** - Better to ship less that works perfectly
- **Document as You Go** - Don't leave it for later
- **Test Continuously** - Don't wait until the end
- **Commit Often** - Every 30-60 minutes

## Resources

- Full methodology: `docs/planning/project_plan/methodology.md`
- Roadmap: `docs/planning/project_plan/roadmap.md`
- Daily workflow: `docs/planning/project_plan/workflow.md`
- Priorities: `docs/planning/project_plan/priorities.md`
- Phase plans: `docs/planning/project_plan/phases/`
