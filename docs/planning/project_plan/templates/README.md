# Project Templates

This directory contains standardized templates for Simple LMS development documentation.

## Available Templates

### 📋 FEATURE_TEMPLATE.md
**Purpose:** Document new features before and during implementation

**Use for:**
- Feature specifications
- Technical design documents
- Implementation planning
- API design
- Security and compliance documentation

**When to use:** Before starting any new feature development

---

### 🐛 BUG_TEMPLATE.md
**Purpose:** Document bugs, issues, and their resolutions

**Use for:**
- Bug reports
- Issue tracking
- Root cause analysis
- Resolution documentation
- Prevention strategies

**When to use:** When discovering or investigating bugs

---

### 📚 WIKI_TEMPLATE.md
**Purpose:** Create comprehensive wiki documentation

**Use for:**
- User guides
- Developer documentation
- API reference pages
- Architecture documentation
- How-to guides
- Troubleshooting guides

**When to use:** Creating any wiki or documentation page

---

### ⏱️ TIMESHEET_TEMPLATE.md
**Purpose:** Track development time and progress

**Use for:**
- Time logging
- Progress tracking
- Productivity analysis
- Retrospective data
- Compliance tracking (FERPA, WCAG, Security)

**When to use:** Weekly or monthly time tracking

---

## How to Use Templates

### 1. Copy the Template

```bash
# Copy to your working directory
cp docs/planning/project_plan/templates/FEATURE_TEMPLATE.md \
   docs/planning/project_plan/phases/phase-X/features/my-feature.md
```

### 2. Rename Appropriately

Use descriptive names:
- Features: `feature-name.md` (e.g., `jwt-authentication.md`)
- Bugs: `bug-short-description.md` (e.g., `bug-login-timeout.md`)
- Wiki: `topic-name.md` (e.g., `getting-started.md`)
- Timesheet: `YYYY-MM-timesheet.md` (e.g., `2026-04-timesheet.md`)

### 3. Fill in All Sections

- Replace all placeholder text
- Remove sections that don't apply (mark as N/A if required)
- Add additional sections as needed
- Update dates and metadata

### 4. Keep Updated

- Update status as work progresses
- Add notes and observations
- Link to related documents
- Maintain changelog

---

## Template Customization

### Adding Custom Sections

Feel free to add sections specific to your needs:

```markdown
## Custom Section

Your custom content here
```

### Removing Sections

If a section doesn't apply:
- Remove it entirely, OR
- Mark as "N/A" if it's a required section

### Creating New Templates

If you create a new template:
1. Add it to this directory
2. Document it in this README
3. Follow the same format and structure
4. Include clear instructions

---

## GitHub Integration

### Using with GitHub Issues

These templates are GitHub-compatible and can be used with:
- GitHub Issues
- GitHub Discussions
- Pull Request descriptions
- Project documentation

### Markdown Features

Templates use standard GitHub Markdown:
- ✅ Task lists: `- [ ]` and `- [x]`
- 📊 Tables
- 💡 Emojis
- 🔗 Links
- ```code blocks```
- > Blockquotes

---

## Best Practices

### Feature Templates
- Write specs before coding
- Include security and compliance sections
- Document API contracts clearly
- Add acceptance criteria
- Link to related issues/PRs

### Bug Templates
- Provide clear reproduction steps
- Include environment details
- Document root cause analysis
- Add prevention strategies
- Link to fixes and tests

### Wiki Templates
- Write for your audience
- Include examples and code snippets
- Add troubleshooting sections
- Keep updated with changes
- Link to related pages

### Timesheet Templates
- Log time consistently (daily or weekly)
- Be honest about time spent
- Track blockers and challenges
- Note accomplishments
- Use for retrospectives

---

## Template Locations

Templates are available in multiple locations:

### Central Templates (Source of Truth)
`docs/planning/project_plan/templates/`

### Phase-Specific Templates (Examples)
- `docs/planning/project_plan/phases/phase-1-foundation/templates/`
- `docs/planning/project_plan/phases/phase-2-core-features/templates/`
- `docs/planning/project_plan/phases/phase-3-advanced-features/templates/`
- `docs/planning/project_plan/phases/phase-4-production/templates/`

---

## Questions?

If you have questions about using these templates:
1. Check the template itself for inline instructions
2. Review examples in phase directories
3. Ask in project discussions
4. Contact: dsmith.techie+simple-lms@gmail.com

---

## Contributing

To improve these templates:
1. Create an issue describing the improvement
2. Submit a pull request with changes
3. Update this README if adding new templates
4. Get review and approval

---

**Last Updated:** 2026-03-12  
**Maintainer:** @dsmith
