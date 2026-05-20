# CareerGraph Wiki MCP UI

A personal Markdown LLM Wiki with MCP integration for evidence-based career intelligence.

## Features

- **Wiki Management**: Create, edit, delete, and lint Markdown pages with frontmatter
- **Ask Anything**: Get cited answers from wiki evidence with confidence scoring
- **Graph Viewer**: Visual exploration of knowledge relationships via Sigma.js
- **Source Sync**: Import from GitHub, Vercel, Cloudflare (with secret redaction)
- **Career Intelligence**: Skills analysis, opportunity matching, resume generation

## Project Structure

```
careergraph-wiki-mcp-ui/
├── apps/
│   ├── web/              # Next.js frontend
│   └── api/              # FastAPI backend
├── packages/
│   ├── schemas/          # Shared TypeScript schemas
│   ├── wiki-core/        # Wiki parsing and graph logic
│   └── test-fixtures/    # Test fixtures
└── wiki/                 # Markdown wiki content
```

## Getting Started

### Prerequisites

- Node.js 20+
- Python 3.12+
- pnpm 9+

### Installation

```bash
# Install dependencies
pnpm install

# Set up environment
cp .env.example .env

# Run API
cd apps/api
uvicorn app.main:app --reload

# Run Web UI (in another terminal)
cd apps/web
pnpm dev
```

## Key Commands

```bash
# Development
pnpm dev              # Start all services
pnpm lint            # Lint code
pnpm test            # Run tests
pnpm typecheck       # Type check

# Production
pnpm build           # Build all packages
pnpm start           # Start production server
```

## Architecture

### Backend (FastAPI)
- Wiki file operations with path safety
- RAG-based Q&A with LangGraph
- Graph extraction from wikilinks
- Source connectors (GitHub, Vercel, Cloudflare)
- Secret redaction for security

### Frontend (Next.js)
- Wiki explorer and editor
- Ask interface with citations
- Interactive graph viewer (Sigma.js)
- Career intelligence dashboard

### Data Flow
1. Wiki pages stored as Markdown with frontmatter
2. Graph built from wikilinks and metadata
3. RAG retrieves relevant chunks for questions
4. All answers include citations or disclose missing evidence

## Security

- No secrets persisted (redaction before storage)
- Path traversal prevention
- Input validation on all endpoints
- Evidence-first claims (no fake data)

## Testing

```bash
# Run all tests
pytest apps/api/tests
pnpm test

# E2E tests
pnpm exec playwright test
```

## Documentation

- [Configuration Guide](docs/configuration.md)
- [No Mock Data Policy](docs/no-mock-data-policy.md)
- [API Contracts](specs/20260518-131530-careergraph-wiki-mcp-ui/contracts/openapi.yaml)
- [MCP Tools](specs/20260518-131530-careergraph-wiki-mcp-ui/contracts/mcp-tools.md)

## License

MIT
