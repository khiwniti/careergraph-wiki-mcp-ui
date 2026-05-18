# Implementation Plan: CareerGraph Wiki MCP UI

**Branch**: `20260518-131530-careergraph-wiki-mcp-ui` | **Date**: 2026-05-18 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `/specs/20260518-131530-careergraph-wiki-mcp-ui/spec.md`

## Summary

Build a real-state-only MCP-native web UI for a personal Markdown LLM Wiki. The system ingests GitHub, Vercel, and Cloudflare metadata into immutable raw archives, curates Obsidian-compatible wiki pages, renders a graph from real wikilinks/frontmatter, exposes wiki operations through MCP tools/resources, and supports ask-anything career intelligence with citations and confidence. The UI must not use fake domain data, mock graph nodes, or decorative pattern dashboards.

## Technical Context

**Language/Version**: TypeScript 5.x, Node.js 24.x target, Python 3.12 for optional ingestion/agent services  
**Primary Dependencies**: Next.js App Router, React, Tailwind CSS, shadcn/ui primitives, Sigma.js, FastAPI, LangGraph, LlamaIndex, MCP SDK, Zod/Pydantic  
**Storage**: Markdown wiki files as source of truth; SQLite for sync/audit state; Qdrant or LanceDB for vector index; generated graph cache as rebuildable JSON  
**Testing**: Vitest, React Testing Library, Playwright, pytest, contract tests for MCP/API schemas  
**Target Platform**: Local-first desktop web app with deployable frontend/backend services  
**Project Type**: Web application + MCP server + ingestion workers  
**Performance Goals**: Ask response under 60s for 500-page wiki; graph usable at 500 nodes / 1,500 edges; CRUD refresh under 2s for normal pages  
**Constraints**: No persisted secrets; no fake domain data; markdown remains canonical; source sync must be resumable; all claims require evidence or missing-evidence disclosure  
**Scale/Scope**: Single-user v1; 100+ GitHub repos, 100+ Vercel deployments, 50+ Cloudflare records, 500 wiki pages

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **Real State Only**: PASS. Plan includes fixture isolation and no mock domain data in production screens.
- **Markdown Wiki as Source of Truth**: PASS. Markdown is canonical; SQLite/vector/graph are rebuildable caches.
- **Evidence-First Career Claims**: PASS. Ask and career flows require citations, confidence, and missing-evidence disclosure.
- **MCP-Native Capabilities**: PASS. UI uses MCP-backed tools/resources or thin API wrappers over same operations.
- **Testable, Incremental Delivery**: PASS. Tasks are organized by independent user stories with contract/integration/e2e tests.

## Project Structure

### Documentation (this feature)

```text
specs/20260518-131530-careergraph-wiki-mcp-ui/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── mcp-tools.md
│   └── openapi.yaml
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
apps/
├── web/
│   ├── app/
│   │   ├── ask/
│   │   ├── wiki/
│   │   ├── graph/
│   │   ├── sources/
│   │   ├── career/
│   │   └── settings/
│   ├── components/
│   │   ├── graph/
│   │   ├── wiki/
│   │   ├── ask/
│   │   ├── sources/
│   │   └── ui/
│   ├── lib/
│   │   ├── api/
│   │   ├── schemas/
│   │   └── state/
│   └── tests/
└── api/
    ├── app/
    │   ├── main.py
    │   ├── mcp_server.py
    │   ├── routers/
    │   ├── services/
    │   ├── connectors/
    │   ├── agents/
    │   ├── wiki/
    │   └── models/
    └── tests/

packages/
├── schemas/
│   ├── openapi/
│   └── zod/
├── wiki-core/
│   ├── parser/
│   ├── graph/
│   ├── lint/
│   └── indexer/
└── test-fixtures/
    ├── wiki-empty/
    ├── wiki-small/
    └── source-responses/

wiki/
├── SCHEMA.md
├── index.md
├── log.md
├── raw/
├── entities/
├── projects/
├── skills/
├── career/
└── queries/
```

**Structure Decision**: Use a small monorepo so the web UI, API/MCP server, shared schemas, wiki parser, graph builder, and test fixtures remain separately testable. Markdown wiki can later be moved to an external path through `WIKI_ROOT`.

## Phase 0: Research Decisions

See [research.md](./research.md). Key decisions:

- Use Markdown + YAML + wikilinks as source of truth.
- Use MCP tools/resources as the capability boundary.
- Use Sigma.js for the knowledge graph view.
- Use FastAPI + LangGraph for agentic ask/sync workflows.
- Use SQLite for sync/audit metadata and Qdrant/LanceDB for rebuildable semantic search.

## Phase 1: Design Artifacts

- Data model: [data-model.md](./data-model.md)
- MCP tool/resource contract: [contracts/mcp-tools.md](./contracts/mcp-tools.md)
- HTTP API contract: [contracts/openapi.yaml](./contracts/openapi.yaml)
- Quickstart and verification: [quickstart.md](./quickstart.md)

## Implementation Strategy

1. Establish shared schemas and a minimal wiki fixture.
2. Implement wiki-core operations against real markdown files.
3. Expose wiki-core through MCP tools and API routes.
4. Build UI pages that only consume real API state.
5. Add ask-anything retrieval and citation pipeline.
6. Add graph viewer generated from real wikilinks/frontmatter.
7. Add source sync previews for GitHub, Vercel, and Cloudflare.
8. Add career intelligence workflows.
9. Harden security, linting, audit logs, and empty states.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Monorepo with web, api, and packages | Keeps UI, MCP server, parser, and shared schemas independently testable while supporting real source sync | A single Next.js app would blur MCP/tool boundaries and make Python LangGraph/source ingestion harder to test |
| Vector index plus markdown source | Needed for fluent ask-anything retrieval over growing wiki content | Pure keyword search is insufficient for natural language career questions |
| SQLite sync/audit state in addition to markdown | Needed for resumable sync runs, diff previews, and audit logs | Storing all transient sync state in markdown would pollute the wiki and complicate rollback |
