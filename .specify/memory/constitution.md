# CareerGraph Wiki MCP UI Constitution

## Core Principles

### I. Real State Only
The product must never present fake dashboards, placeholder career metrics, mock graph nodes, or template-only cards as real functionality. Every visible project, skill, source, graph edge, sync status, and answer must come from live wiki files, indexed source data, or explicitly marked sample/demo state.

### II. Markdown Wiki as Source of Truth
The canonical knowledge base is an Obsidian-compatible Markdown LLM Wiki with YAML frontmatter, wikilinks, raw source archives, index, schema, and log files. Databases and vector indexes are derived caches that can be rebuilt from the wiki.

### III. Evidence-First Career Claims
Career statements must be traceable to evidence from GitHub, Vercel, Cloudflare, or user-curated pages. Generated resumes, opportunity matches, skill summaries, and portfolio claims must cite supporting pages or raw sources and must expose confidence.

### IV. MCP-Native Capabilities
The UI must reflect capabilities exposed through MCP tools/resources/prompts or through thin API wrappers around those same capabilities. If a capability is not exposed by the backend, the UI must not pretend it exists.

### V. Testable, Incremental Delivery
Each user story must be independently testable and deliver real user value. Contract tests, integration tests, and end-to-end checks must cover wiki CRUD, graph generation, sync flows, and ask-anything responses before broad polish.

## Security and Privacy Constraints
- Never store API tokens, secret environment variable values, private keys, or credential material in wiki pages, raw source files, logs, vector indexes, or browser state.
- Ingest environment variable names only when useful; never ingest values.
- Provide source visibility labels: public, private, sensitive, and ignored.
- Redact secrets from logs, UI errors, and agent traces.
- Require explicit user approval before publishing, deleting, or syncing destructive changes to external platforms.

## Product Quality Gates
- No UI screen ships with hardcoded domain data unless it is isolated in fixtures and labeled as test/demo data.
- Graph nodes and edges must be generated from actual wikilinks/frontmatter, not static mock arrays.
- Ask-anything answers must cite wiki pages or raw sources and disclose when evidence is missing.
- Every write action must update the wiki log and keep index/graph/search state consistent.
- Empty states must guide setup without inventing data.

## Governance
This constitution supersedes conflicting implementation preferences. Any deviation must be documented in the feature plan under Complexity Tracking with a simpler alternative and reason for rejection.

**Version**: 1.0.0 | **Ratified**: 2026-05-18 | **Last Amended**: 2026-05-18
