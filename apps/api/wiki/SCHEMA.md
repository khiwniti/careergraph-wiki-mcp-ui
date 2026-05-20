# Wiki Schema

This document describes the structure and conventions of the CareerGraph Wiki.

## Directory Structure

\`\`\`
wiki/
├── SCHEMA.md          # This file - schema documentation
├── index.md           # Auto-generated index of all pages
├── log.md             # Audit log of all changes
├── raw/               # Immutable raw archives from source sync
├── entities/          # Entity pages (people, organizations)
├── projects/          # Project documentation
├── skills/            # Skill definitions and evidence
├── career/            # Career-related pages
└── queries/           # Saved queries and answers
\`\`\`

## Page Types

### Projects
- Location: `projects/`
- Purpose: Document projects, their tech stack, outcomes
- Frontmatter: `type: project`, `tags: [tech, stack]`

### Skills
- Location: `skills/`
- Purpose: Define skills with evidence
- Frontmatter: `type: skill`, `tags: [category]`

### Career
- Location: `career/`
- Purpose: Career goals, opportunities, resume bullets
- Frontmatter: `type: career`

## Linking

Use wikilinks: `[[page-name]]` or `[[page-name|Display Text]]`

## Tags

Use frontmatter tags and inline #tags for categorization.
