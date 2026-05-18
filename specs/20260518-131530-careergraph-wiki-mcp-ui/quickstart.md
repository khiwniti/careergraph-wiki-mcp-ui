# Quickstart: CareerGraph Wiki MCP UI

## Prerequisites

- Node.js 24.x
- Python 3.12
- pnpm
- uv or pip
- Optional: local Qdrant or LanceDB

## Setup

```bash
cd /Users/admin/careergraph-wiki-mcp-ui
cp .env.example .env
pnpm install
uv venv .venv
source .venv/bin/activate
uv pip install -r apps/api/requirements.txt
```

## Initialize the wiki

```bash
pnpm wiki:init --root ./wiki
pnpm wiki:lint --root ./wiki
```

Expected:
- `wiki/SCHEMA.md`, `wiki/index.md`, and `wiki/log.md` exist.
- Lint reports no broken links for an empty wiki.

## Run the API/MCP server

```bash
source .venv/bin/activate
uvicorn apps.api.app.main:app --reload --port 8000
```

Verify:

```bash
curl http://localhost:8000/health
```

Expected: health JSON with API, wiki root, and index status.

## Run the web UI

```bash
pnpm --filter web dev
```

Open:
- `http://localhost:3000/ask`
- `http://localhost:3000/wiki`
- `http://localhost:3000/graph`
- `http://localhost:3000/sources`
- `http://localhost:3000/career`

## Verify no mock domain data

With an empty wiki:
- Ask page shows setup guidance and cannot fabricate answers.
- Graph page shows empty state without fake nodes.
- Career page says evidence is missing.

## Seed a real local test page

```bash
pnpm wiki:create projects/test-project --title "Test Project" --type project --tag project
pnpm wiki:create skills/nextjs --title "Next.js" --type skill --tag skill
pnpm wiki:link projects/test-project skills/nextjs
pnpm wiki:reindex
```

Then ask:

```text
Which projects prove my Next.js experience?
```

Expected:
- Answer cites `projects/test-project` and `skills/nextjs`.
- Graph has real nodes and one real edge.

## Sync sources

```bash
pnpm sources:github:preview
pnpm sources:vercel:preview
pnpm sources:cloudflare:preview
```

Expected:
- Raw source files are created only after redaction checks.
- Proposed changes are shown before modifying curated pages.
- No credential values appear in files or logs.

## Test commands

```bash
pnpm lint
pnpm test
pnpm e2e
pytest apps/api/tests -q
```
