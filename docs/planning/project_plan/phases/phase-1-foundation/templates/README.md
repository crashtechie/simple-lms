# Phase 1 Templates

This directory contains reusable templates for Phase 1 documentation.

## Purpose

Provide consistent templates for common documentation needs during Phase 1.

## Available Templates

### 📋 FEATURE_TEMPLATE.md
**Purpose:** Document new features before and during implementation

Use for documenting Phase 1 features like:
- Infrastructure setup
- Authentication system
- JWT token management
- Security features
- Audit logging

### 🐛 BUG_TEMPLATE.md
**Purpose:** Document bugs, issues, and their resolutions

Use for tracking Phase 1 bugs related to:
- Docker environment issues
- Authentication bugs
- Security vulnerabilities
- Database issues
- CI/CD problems

### 📚 WIKI_TEMPLATE.md
**Purpose:** Create comprehensive wiki documentation

Use for Phase 1 documentation like:
- Setup guides
- Authentication guides
- Security documentation
- Deployment guides
- Troubleshooting guides

### ⏱️ TIMESHEET_TEMPLATE.md
**Purpose:** Track development time and progress

Use for tracking Phase 1 work:
- Infrastructure setup time
- Authentication development time
- Security implementation time
- Testing time
- Documentation time

## Using Templates

1. **Copy the template file**
   ```bash
   cp FEATURE_TEMPLATE.md ../features/my-feature.md
   ```

2. **Rename with your specific use case**
   - Features: `feature-name.md`
   - Bugs: `bug-description.md`
   - Wiki: `topic-name.md`
   - Timesheet: `YYYY-MM-timesheet.md`

3. **Fill in all sections**
   - Replace placeholder text
   - Remove N/A sections
   - Add custom sections as needed

4. **Save in the appropriate directory**
   - Features → `../features/`
   - Bugs → `../bugs/`
   - Wiki → `docs/wiki/`
   - Timesheet → Keep in personal location

## Template Source

These templates are copied from the central template repository:
`docs/planning/project_plan/templates/`

For the latest versions and detailed instructions, see:
[Central Templates README](../../../templates/README.md)

## Creating New Templates

If you find yourself creating similar documents repeatedly:
1. Create a template in this directory
2. Document its purpose in this README
3. Consider adding it to the central templates
4. Use it for future similar documents
