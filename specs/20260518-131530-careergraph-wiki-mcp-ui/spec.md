# Feature Specification: CareerGraph Wiki MCP UI

**Feature Branch**: `20260518-131530-careergraph-wiki-mcp-ui`  
**Created**: 2026-05-18  
**Status**: Draft  
**Input**: User description: "Create a real MCP UI for a personal LLM Wiki powered by GitHub, Vercel, and Cloudflare data; it must support fluent ask-anything queries, a beautiful graph viewer, and complete management without mockups or fake pattern components."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ask Anything From Verified Wiki Evidence (Priority: P1)

As the owner of the personal wiki, I can ask natural-language questions about my projects, skills, deployments, domains, and career evidence, and receive answers grounded in real wiki pages and raw sources.

**Why this priority**: This is the core product promise: a fluent LLM Wiki that can answer career and personal project questions without hallucinated claims.

**Independent Test**: Create a small wiki with one project page, one skill page, one deployment page, and raw source references. Ask "Which projects prove production AI app experience?" and verify the answer cites the relevant pages, explains confidence, and says when evidence is missing.

**Acceptance Scenarios**:

1. **Given** indexed wiki pages with evidence links, **When** the user asks a career question, **Then** the system returns a concise answer with citations to specific wiki pages and evidence sources.
2. **Given** the wiki has no supporting evidence for a claim, **When** the user asks whether they have that skill, **Then** the answer states that evidence is missing instead of inventing experience.
3. **Given** multiple relevant pages exist, **When** the user asks a broad question, **Then** the system synthesizes across pages and shows which pages were used.
4. **Given** the answer is a valuable synthesis, **When** the user chooses to save it, **Then** the system creates or updates a query page in the wiki and logs the action.

---

### User Story 2 - Manage the Markdown LLM Wiki Without Leaving the UI (Priority: P1)

As the owner, I can browse, create, edit, delete, and validate wiki pages from the UI while preserving YAML frontmatter, wikilinks, index entries, backlinks, and log history.

**Why this priority**: The wiki must be easy to manage. If management requires manual file editing for basic tasks, the product will not be fluent or reliable.

**Independent Test**: Create a new project page through the UI, edit its tags and wikilinks, delete a test page, and verify the markdown files, index, graph, search index, and log are consistent afterward.

**Acceptance Scenarios**:

1. **Given** a wiki exists, **When** the user opens Wiki Explorer, **Then** pages are listed from real files with type, tags, updated date, confidence, and source count.
2. **Given** a user edits markdown/frontmatter, **When** they save, **Then** the system validates required fields and writes the page to disk.
3. **Given** a page is created or deleted, **When** the action completes, **Then** index.md and log.md reflect the change.
4. **Given** a page links to another page, **When** the graph is refreshed, **Then** backlinks and edges are updated from actual wikilinks.

---

### User Story 3 - Explore a Real Graph View of Projects, Skills, Sources, and Deployments (Priority: P2)

As the owner, I can visually explore a graph generated from wiki pages and source metadata, filtering by project, skill, repository, deployment, domain, provider, confidence, and career value.

**Why this priority**: The user explicitly wants a beautiful graph viewer, but the viewer must represent real wiki relationships rather than decorative mock nodes.

**Independent Test**: With at least ten pages linked by wikilinks and frontmatter source references, open the graph, filter to "production projects," click a node, and verify the real wiki page opens with evidence.

**Acceptance Scenarios**:

1. **Given** wiki pages with wikilinks, **When** the graph view loads, **Then** it displays nodes and edges derived from those pages.
2. **Given** a user filters by type or tag, **When** a filter is applied, **Then** only matching real nodes and their relevant edges remain visible.
3. **Given** the user selects a node, **When** the detail panel opens, **Then** it shows the real page title, summary, tags, sources, backlinks, and edit action.
4. **Given** the wiki is empty, **When** the graph view loads, **Then** it shows a setup-oriented empty state without fake graph data.

---

### User Story 4 - Sync GitHub, Vercel, and Cloudflare Into the Wiki (Priority: P2)

As the owner, I can connect source accounts, preview changes, and sync GitHub, Vercel, and Cloudflare data into raw archives and curated wiki pages without storing secrets or overwriting curated content unexpectedly.

**Why this priority**: The wiki becomes valuable when it reflects real work evidence from repositories, deployments, and domains.

**Independent Test**: Configure test tokens, sync one GitHub account, one Vercel project, and one Cloudflare zone; verify raw files are created, derived pages are proposed, secrets are not persisted, and the user can approve/reject changes.

**Acceptance Scenarios**:

1. **Given** valid GitHub credentials, **When** the user runs sync, **Then** repositories, README summaries, languages, topics, and contribution signals are archived and proposed for wiki updates.
2. **Given** valid Vercel credentials, **When** the user runs sync, **Then** projects, deployments, production URLs, frameworks, and domains are archived and linked to matching wiki projects when possible.
3. **Given** valid Cloudflare credentials, **When** the user runs sync, **Then** zones, DNS records, Workers/Pages metadata, and account-level infrastructure evidence are archived without secret values.
4. **Given** proposed changes conflict with curated pages, **When** the preview is shown, **Then** the user can approve, reject, or manually merge changes before files are written.

---

### User Story 5 - Analyze Career Opportunities From Real Evidence (Priority: P3)

As the owner, I can generate resume sections, portfolio summaries, skill-gap reports, and job/opportunity matches based only on verified wiki evidence.

**Why this priority**: The ultimate focus is career opportunity, but it depends on the wiki, evidence, and query foundation being reliable first.

**Independent Test**: Paste a job description and verify the system returns matching skills, missing skills, strongest supporting projects, weak evidence areas, and resume bullets with citations.

**Acceptance Scenarios**:

1. **Given** verified project and skill pages, **When** the user requests a resume summary, **Then** the system generates concise bullets with citations and confidence.
2. **Given** a job description, **When** the user asks for fit analysis, **Then** the system maps requirements to verified evidence, partial evidence, and gaps.
3. **Given** a weakly evidenced skill, **When** the system reports it, **Then** it suggests concrete project/wiki improvements rather than overstating experience.

---

### Edge Cases

- The wiki has no pages yet: the UI must show setup actions and never render fake projects or fake graph nodes.
- A source connector token is missing, expired, or under-scoped: sync must fail safely with a redacted, actionable error.
- A repository has no README or unclear project purpose: derived pages must be marked low confidence and queued for review.
- A Vercel deployment exists without an obvious GitHub repository link: create an unresolved relationship that the user can manually link.
- Cloudflare DNS records include sensitive hostnames or internal records: mark sensitive records and allow exclusion from career-facing views.
- LLM answer retrieval finds conflicting pages: disclose conflict and cite both pages.
- A user deletes a page that other pages link to: warn about broken links and offer safe unlink/update options.
- Markdown frontmatter is invalid: block save with clear validation messages and preserve the user's unsaved draft.
- Vector index is stale or missing: rebuild from markdown source of truth.
- Large repositories or many deployments exceed API rate limits: sync incrementally and resume from last checkpoint.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST maintain an Obsidian-compatible Markdown LLM Wiki with SCHEMA.md, index.md, log.md, raw source archives, wikilinks, YAML frontmatter, and typed page folders.
- **FR-002**: Users MUST be able to create, read, update, delete, search, and validate wiki pages through the UI.
- **FR-003**: System MUST update index.md and log.md after every wiki write action.
- **FR-004**: System MUST derive graph nodes and edges from actual wiki pages, wikilinks, and source metadata.
- **FR-005**: System MUST provide a graph viewer with filtering, node details, backlinks, and direct edit navigation.
- **FR-006**: System MUST provide an ask-anything interface that answers from indexed wiki content and cites supporting pages or raw sources.
- **FR-007**: System MUST explicitly state when evidence is missing, low-confidence, stale, or contradictory.
- **FR-008**: System MUST expose wiki capabilities through MCP tools/resources/prompts so agent orchestrators can operate the same capabilities as the UI.
- **FR-009**: System MUST provide source sync flows for GitHub repositories/profile data, Vercel projects/deployments/domains, and Cloudflare zones/DNS/Workers/Pages metadata.
- **FR-010**: System MUST archive raw source snapshots separately from curated wiki pages.
- **FR-011**: System MUST preview proposed source-derived wiki changes before applying them when existing curated pages would be modified.
- **FR-012**: System MUST prevent API tokens, environment variable values, private keys, and other credentials from being stored in wiki pages, raw files, logs, browser state, or indexes.
- **FR-013**: System MUST support career analysis workflows including strongest skills, best evidence projects, resume generation, portfolio summary, opportunity match, and skill-gap analysis.
- **FR-014**: System MUST include empty states that guide real setup and clearly distinguish demo/test fixtures from real user data.
- **FR-015**: System MUST support rebuilding search/vector indexes and graph caches from the markdown wiki source of truth.
- **FR-016**: System MUST maintain an audit trail for page writes, sync runs, generated analyses, and destructive operations.
- **FR-017**: System MUST include validation/linting for broken wikilinks, orphan pages, invalid tags, missing frontmatter, stale pages, low-confidence claims, and source drift.
- **FR-018**: System MUST support export/import or backup of the wiki directory without requiring the application database.

### Key Entities *(include if feature involves data)*

- **WikiPage**: A markdown page with slug, title, type, frontmatter, body, tags, sources, confidence, timestamps, outgoing links, and backlinks.
- **RawSource**: Immutable source snapshot from GitHub, Vercel, Cloudflare, pasted content, or future connectors, including source URL/ID, ingestion timestamp, hash, visibility, and redaction status.
- **GraphNode**: A visual representation of a wiki page, source, skill, project, deployment, domain, or provider generated from wiki data.
- **GraphEdge**: A relationship generated from wikilinks, frontmatter references, or source-derived links such as project-to-repository or deployment-to-domain.
- **ConnectorAccount**: Configuration and health metadata for GitHub, Vercel, or Cloudflare sync, excluding secret values.
- **SyncRun**: A source ingestion run with provider, status, timestamps, counts, warnings, errors, proposed changes, and redacted logs.
- **ProposedChange**: A pending create/update/delete/merge operation against wiki files generated by source sync or an agent workflow.
- **AskSession**: A user query, retrieval trace, answer, citations, confidence, and optional saved query page.
- **CareerClaim**: A statement about the user's skills, projects, production experience, or opportunity fit with evidence links and confidence.
- **OpportunityAnalysis**: A comparison between an opportunity/job description and verified wiki evidence, including matches, gaps, recommendations, and generated resume bullets.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A new user can initialize an empty wiki, add a real project page, view it in the graph, and ask a cited question in under 15 minutes.
- **SC-002**: 100% of ask-anything answers include citations or explicitly state that no supporting evidence was found.
- **SC-003**: 0 credential values are persisted in wiki files, raw source archives, logs, vector indexes, or client-side storage during source sync tests.
- **SC-004**: At least 95% of wiki CRUD operations update page files, index, log, graph cache, and search index consistently within one user action.
- **SC-005**: Graph view renders 500 nodes and 1,500 edges with usable pan/zoom/filter interactions on a typical laptop.
- **SC-006**: Source sync can ingest at least 100 repositories, 100 deployments, and 50 DNS records incrementally without losing progress after interruption.
- **SC-007**: Career opportunity analysis identifies matched evidence, missing evidence, and recommended improvements for a pasted job description in under 60 seconds for a 500-page wiki.
- **SC-008**: Linting detects broken wikilinks, missing required frontmatter, invalid tags, and orphan pages with at least 95% accuracy on seeded test fixtures.
- **SC-009**: Empty-state screens contain no fake domain data and guide the user to connect sources or create real wiki pages.

## Assumptions

- The initial product is for a single owner, not multi-tenant team collaboration.
- Markdown files are the durable source of truth; databases, graph data, and vector stores are rebuildable caches.
- The first UI targets desktop web usage; responsive support is included but native mobile is out of scope for v1.
- Obsidian compatibility is required, but the product does not depend on Obsidian being installed.
- Source connectors use user-provided API tokens or OAuth in later phases; token entry/storage is handled via secure environment configuration for the MVP.
- GitHub, Vercel, and Cloudflare writes are out of scope for v1 except local wiki writes based on synced metadata.
- Users may manually curate wiki pages; automated sync must preserve human edits unless explicitly approved.
