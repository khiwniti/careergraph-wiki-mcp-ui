"""
Wiki Initializer

Creates the initial wiki directory structure with:
- SCHEMA.md - Documentation of the wiki structure
- index.md - Auto-generated index of all pages
- log.md - Audit log of changes
- Subdirectories for organized content
"""
import os
from pathlib import Path


SCHEMA_TEMPLATE = """# Wiki Schema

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
"""

INDEX_TEMPLATE = """# Wiki Index

Auto-generated index of all wiki pages.

<!-- This file is auto-generated. Do not edit manually. -->

## Pages

{content}

## Statistics

- Total Pages: {count}
- Last Updated: {timestamp}
"""

LOG_TEMPLATE = """# Wiki Change Log

Auto-generated log of all wiki changes.

<!-- This file is auto-generated. Do not edit manually. -->

## Recent Changes

{content}

## Format

Each entry includes:
- Timestamp
- Operation (CREATE, UPDATE, DELETE)
- Page path
- Summary
"""


def initialize_wiki(wiki_root: str) -> dict:
    """
    Initialize wiki directory structure.
    
    Returns a dict with created directories and files.
    """
    wiki_path = Path(wiki_root)
    
    # Create subdirectories
    subdirs = ['raw', 'entities', 'projects', 'skills', 'career', 'queries']
    created_dirs = []
    created_files = []
    
    for subdir in subdirs:
        dir_path = wiki_path / subdir
        if not dir_path.exists():
            dir_path.mkdir(parents=True, exist_ok=True)
            created_dirs.append(str(dir_path))
    
    # Create SCHEMA.md
    schema_path = wiki_path / 'SCHEMA.md'
    if not schema_path.exists():
        schema_path.write_text(SCHEMA_TEMPLATE)
        created_files.append(str(schema_path))
    
    # Create index.md
    index_path = wiki_path / 'index.md'
    if not index_path.exists():
        index_path.write_text(INDEX_TEMPLATE.format(
            content='*No pages yet.*',
            count=0,
            timestamp='N/A'
        ))
        created_files.append(str(index_path))
    
    # Create log.md
    log_path = wiki_path / 'log.md'
    if not log_path.exists():
        log_path.write_text(LOG_TEMPLATE.format(
            content='*No changes yet.*',
        ))
        created_files.append(str(log_path))
    
    return {
        'wiki_root': str(wiki_path),
        'created_dirs': created_dirs,
        'created_files': created_files,
        'initialized': True,
    }


def get_wiki_structure(wiki_root: str) -> dict:
    """
    Get current wiki structure without modifying.
    """
    wiki_path = Path(wiki_root)
    
    if not wiki_path.exists():
        return {'exists': False}
    
    subdirs = ['raw', 'entities', 'projects', 'skills', 'career', 'queries']
    existing_dirs = []
    
    for subdir in subdirs:
        if (wiki_path / subdir).exists():
            existing_dirs.append(str(wiki_path / subdir))
    
    return {
        'exists': True,
        'root': str(wiki_path),
        'subdirs': existing_dirs,
        'has_schema': (wiki_path / 'SCHEMA.md').exists(),
        'has_index': (wiki_path / 'index.md').exists(),
        'has_log': (wiki_path / 'log.md').exists(),
    }
