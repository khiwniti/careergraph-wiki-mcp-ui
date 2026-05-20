#!/usr/bin/env python3
"""
Create Sample Wiki Pages

Creates sample wiki pages to demonstrate the graph functionality.
Run this if you don't have a GitHub token yet.
"""
import os
from pathlib import Path

def create_sample_wiki():
    """Create sample wiki pages for demonstration."""
    
    wiki_root = Path('./wiki')
    wiki_root.mkdir(exist_ok=True)
    
    # Create SCHEMA.md
    with open(wiki_root / 'SCHEMA.md', 'w') as f:
        f.write("""# Wiki Schema

This wiki uses frontmatter metadata and wikilinks to organize knowledge.

## Frontmatter Format

```yaml
---
title: Page Title
type: skill|project|career|profile
tags: [tag1, tag2]
provider: github|vercel|manual
---
```

## Wikilinks

Use [[Page Title]] to link between pages. The graph automatically builds from these links.
""")
    
    # Create index.md
    with open(wiki_root / 'index.md', 'w') as f:
        f.write("""---
title: Home
type: index
---

# CareerGraph Wiki

Welcome to your personal knowledge base!

## Sections

- [[Skills]] - Your technical skills
- [[Projects]] - Your projects and work
- [[Career]] - Career goals and opportunities

## Recent Changes

See [[log.md]] for recent changes.
""")
    
    # Create log.md
    with open(wiki_root / 'log.md', 'w') as f:
        f.write("""# Change Log

## 2024-01-01

- Created initial wiki structure
- Added sample pages for skills and projects
""")
    
    # Create Skills page
    skills_dir = wiki_root / 'skills'
    skills_dir.mkdir(exist_ok=True)
    
    with open(skills_dir / 'python.md', 'w') as f:
        f.write("""---
title: Python
type: skill
tags: [programming, backend]
confidence: 0.9
---

# Python

I use [[Python]] for backend development and scripting.

## Experience

- Built REST APIs with [[FastAPI]]
- Worked with data using pandas and numpy
- Automated tasks with Python scripts

## Related

- [[FastAPI]]
- [[Django]]
- [[Data Science]]
""")
    
    with open(skills_dir / 'fastapi.md', 'w') as f:
        f.write("""---
title: FastAPI
type: skill
tags: [python, api, backend]
confidence: 0.8
---

# FastAPI

Modern Python web framework for building APIs.

## Projects Using FastAPI

- [[CareerGraph API]] - Main backend
- Various microservices

## Related

- [[Python]]
- [[Node.js]]
- [[API Design]]
""")
    
    with open(skills_dir / 'typescript.md', 'w') as f:
        f.write("""---
title: TypeScript
type: skill
tags: [programming, frontend, backend]
confidence: 0.85
---

# TypeScript

Type-safe JavaScript for frontend and backend development.

## Usage

- [[Next.js]] applications
- React components
- Node.js backends

## Related

- [[JavaScript]]
- [[React]]
- [[Node.js]]
""")
    
    # Create Projects page
    projects_dir = wiki_root / 'projects'
    projects_dir.mkdir(exist_ok=True)
    
    with open(projects_dir / 'careergraph.md', 'w') as f:
        f.write("""---
title: CareerGraph Wiki MCP UI
type: project
tags: [wiki, llm, career]
provider: github
status: active
---

# CareerGraph Wiki MCP UI

A personal Markdown LLM Wiki with MCP integration for evidence-based career intelligence.

## Tech Stack

- **Frontend**: [[Next.js]], [[React]], [[Tailwind CSS]]
- **Backend**: [[FastAPI]], [[Python]]
- **AI**: [[LangGraph]], NVIDIA NIM

## Features

- Wiki management with CRUD operations
- Ask anything with cited answers
- Interactive knowledge graph
- Source sync from GitHub, Vercel, Cloudflare

## Related

- [[Python]]
- [[TypeScript]]
- [[RAG]]
""")
    
    with open(projects_dir / 'github-portfolio.md', 'w') as f:
        f.write("""---
title: GitHub Portfolio
type: project
tags: [portfolio, github]
provider: github
status: active
---

# GitHub Portfolio

Collection of open source projects and contributions.

## Highlights

- Multiple repositories with [[Python]] and [[TypeScript]]
- Active contributions to open source
- CI/CD pipelines

## Related

- [[GitHub]]
- [[Open Source]]
""")
    
    # Create Career page
    career_dir = wiki_root / 'career'
    career_dir.mkdir(exist_ok=True)
    
    with open(career_dir / 'goals.md', 'w') as f:
        f.write("""---
title: Career Goals 2024
type: career
tags: [goals, planning]
---

# Career Goals 2024

## Technical Goals

- Master [[RAG]] systems and LLM integration
- Build production-ready [[MCP]] servers
- Contribute to open source [[Python]] projects

## Learning

- Deepen knowledge of [[Graph Theory]]
- Learn more about [[Vector Databases]]

## Related

- [[Skills]]
- [[Projects]]
""")
    
    print("✅ Created sample wiki pages:")
    print("   - wiki/SCHEMA.md")
    print("   - wiki/index.md")
    print("   - wiki/log.md")
    print("   - wiki/skills/python.md")
    print("   - wiki/skills/fastapi.md")
    print("   - wiki/skills/typescript.md")
    print("   - wiki/projects/careergraph.md")
    print("   - wiki/projects/github-portfolio.md")
    print("   - wiki/career/goals.md")
    print()
    print("📊 Your wiki now has sample data!")
    print()
    print("Next steps:")
    print("1. Run: cd apps/api && uvicorn app.main:app --reload")
    print("2. Run: cd apps/web && pnpm dev")
    print("3. Visit: http://localhost:3000/graph")
    print()
    print("To sync your REAL GitHub data:")
    print("1. Get a token from: https://github.com/settings/tokens")
    print("2. Add to .env: GITHUB_TOKEN=ghp_your_token")
    print("3. Run: python apps/api/scripts/sync_github_wiki.py")

if __name__ == '__main__':
    create_sample_wiki()
