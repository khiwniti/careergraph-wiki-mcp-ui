# Research: CareerGraph Wiki MCP UI

## Decision 1: Markdown LLM Wiki as source of truth

**Decision**: Use Obsidian-compatible Markdown files with YAML frontmatter, wikilinks, raw source archives, index.md, SCHEMA.md, and log.md as the canonical knowledge base.

**Rationale**: Markdown is human-editable, git-versionable, portable, agent-friendly, and graph-friendly through wikilinks. It keeps the personal knowledge base useful even if the app is not running.

**Alternatives considered**:
- Neo4j-first graph database: powerful but more operationally complex and less manually editable.
- Postgres-first CMS: good CRUD but weaker graph/Obsidian compatibility.
- Vector database as source of truth: not suitable because embeddings are derived, lossy indexes.

## Decision 2: MCP-native capability boundary

**Decision**: Implement the core wiki and source operations as MCP tools/resources/prompts, then let the web API call the same service layer.

**Rationale**: The user wants compatibility with agent orchestration frameworks. MCP provides a standard tool interface for LangGraph and other agents, while the UI remains honest about what capabilities exist.

**Alternatives considered**:
- UI-only API without MCP: easier initially but fails the agent orchestration requirement.
- Separate MCP and UI logic: risks drift and inconsistent behavior.

## Decision 3: Sigma.js for the graph viewer

**Decision**: Use Sigma.js for the knowledge graph visualization.

**Rationale**: Sigma.js handles larger node/edge counts and attractive force-directed exploration better than generic flow libraries. The graph is knowledge topology, not a workflow editor.

**Alternatives considered**:
- React Flow: better for node-based editors/workflows, less ideal for large knowledge graphs.
- Cytoscape.js: strong graph algorithms but heavier UI customization for the desired look.

## Decision 4: FastAPI + LangGraph for backend agent workflows

**Decision**: Use FastAPI for HTTP/MCP hosting and LangGraph for orchestrated ask, sync, lint, and career-analysis workflows.

**Rationale**: Python has mature LLM tooling, ingestion libraries, and LangGraph support. FastAPI makes contracts explicit and testable.

**Alternatives considered**:
- Hono/Node-only backend: simpler TypeScript story but weaker Python LLM ecosystem.
- Next.js-only backend: convenient but less suitable for long-running sync and agent workflows.

## Decision 5: SQLite for sync/audit state; Qdrant or LanceDB for vectors

**Decision**: Store durable wiki content in markdown, sync/audit metadata in SQLite, and semantic index vectors in Qdrant or LanceDB.

**Rationale**: SQLite is simple and local-first for sync state. Vector storage is rebuildable and should not be the source of truth.

**Alternatives considered**:
- Postgres: useful later for multi-user/cloud deployment, but heavier for MVP.
- Chroma: fast local start, but Qdrant/LanceDB provide cleaner production paths.

## Decision 6: Preview-before-apply for source sync

**Decision**: Source sync generates raw archives and proposed changes; curated page modifications require preview/approval when they touch existing content.

**Rationale**: The user wants an accurate personal/career wiki. Automated overwrites could damage curated claims and portfolio positioning.

**Alternatives considered**:
- Always auto-apply: faster but unsafe.
- Manual-only import: safer but loses the benefit of source connectors.
