# Tasks: CareerGraph Wiki MCP UI

**Input**: Design documents from `/specs/20260518-131530-careergraph-wiki-mcp-ui/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/  
**Tests**: Tests are required because the feature explicitly requires real-state-only behavior, citation accuracy, sync safety, and no mock data.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel because it touches different files or has no dependency on sibling task output.
- **[Story]**: Maps task to a user story: US1 ask-anything, US2 wiki management, US3 graph viewer, US4 source sync, US5 career intelligence.
- Every task names exact intended files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create the monorepo skeleton, quality gates, and fixture boundaries.

- [ ] T001 Create root `package.json`, `pnpm-workspace.yaml`, `tsconfig.base.json`, and `turbo.json` for the monorepo.
- [ ] T002 Create `apps/web/package.json`, `apps/web/next.config.ts`, `apps/web/app/layout.tsx`, and `apps/web/app/page.tsx`.
- [ ] T003 Create `apps/api/pyproject.toml`, `apps/api/requirements.txt`, `apps/api/app/main.py`, and `apps/api/app/__init__.py`.
- [ ] T004 [P] Create shared package skeleton in `packages/schemas`, `packages/wiki-core`, and `packages/test-fixtures`.
- [ ] T005 [P] Configure TypeScript lint/format in `eslint.config.mjs`, `.prettierrc`, and package scripts.
- [ ] T006 [P] Configure Python lint/test in `apps/api/pyproject.toml` with ruff and pytest.
- [ ] T007 [P] Create `.env.example` validation docs in `docs/configuration.md`.
- [ ] T008 Create CI workflow `.github/workflows/ci.yml` for lint, typecheck, unit, contract, and e2e tests.
- [ ] T009 Create `docs/no-mock-data-policy.md` explaining fixture isolation and production UI rules.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Build core schemas, wiki file operations, validation, logging, and API/MCP foundations that block all user stories.

**CRITICAL**: No user story work begins until this phase is complete.

- [ ] T010 Define TypeScript domain schemas in `packages/schemas/src/wiki.ts`, `graph.ts`, `sync.ts`, `ask.ts`, and `career.ts`.
- [ ] T011 Define matching Python Pydantic models in `apps/api/app/models/wiki.py`, `graph.py`, `sync.py`, `ask.py`, and `career.py`.
- [ ] T012 [P] Add schema contract tests comparing TS/Python JSON examples in `packages/schemas/tests/schema_examples.test.ts` and `apps/api/tests/test_schema_examples.py`.
- [ ] T013 Implement wiki path safety utilities in `packages/wiki-core/src/pathSafety.ts` and `apps/api/app/wiki/path_safety.py`.
- [ ] T014 Implement markdown/frontmatter parser in `packages/wiki-core/src/parser.ts` with tests in `packages/wiki-core/tests/parser.test.ts`.
- [ ] T015 Implement Python wiki parser in `apps/api/app/wiki/parser.py` with tests in `apps/api/tests/wiki/test_parser.py`.
- [ ] T016 Implement wiki initializer in `apps/api/app/wiki/initializer.py` to create SCHEMA.md, index.md, log.md, and folders.
- [ ] T017 Implement index/log update service in `apps/api/app/wiki/navigation.py` with tests in `apps/api/tests/wiki/test_navigation.py`.
- [ ] T018 Implement redaction utilities in `apps/api/app/services/redaction.py` with seeded secret-detection tests.
- [ ] T019 Implement SQLite audit/sync repository in `apps/api/app/services/audit.py` and `apps/api/app/services/db.py`.
- [ ] T020 Implement rebuildable graph cache interface in `apps/api/app/wiki/graph_cache.py`.
- [ ] T021 Implement search index abstraction in `apps/api/app/wiki/search_index.py` with no-op local fallback.
- [ ] T022 Create FastAPI router skeletons in `apps/api/app/routers/wiki.py`, `ask.py`, `sources.py`, and `career.py`.
- [ ] T023 Create MCP server skeleton in `apps/api/app/mcp_server.py` with tool/resource registration placeholders.
- [ ] T024 [P] Add frontend API client base in `apps/web/lib/api/client.ts` and generated/shared types import in `apps/web/lib/schemas`.
- [ ] T025 [P] Add app shell/navigation in `apps/web/components/app-shell.tsx` and route placeholders for ask, wiki, graph, sources, career, settings.
- [ ] T026 Add fixture policy enforcement test that scans `apps/web` for banned hardcoded project/skill/domain arrays in `apps/web/tests/noMockDomainData.test.ts`.

**Checkpoint**: Schemas, wiki core, API shell, MCP shell, and no-mock guardrails exist.

---

## Phase 3: User Story 2 - Manage the Markdown LLM Wiki (Priority: P1)

**Goal**: Users can manage real markdown wiki pages through the UI and API.

**Independent Test**: Create, edit, delete, search, and lint pages; verify files, index, log, backlinks, graph cache, and search index update.

### Tests for User Story 2

- [ ] T027 [P] [US2] Write API contract tests for wiki CRUD in `apps/api/tests/contracts/test_wiki_pages.py`.
- [ ] T028 [P] [US2] Write wiki file integration tests in `apps/api/tests/integration/test_wiki_crud_flow.py`.
- [ ] T029 [P] [US2] Write Playwright wiki management flow in `apps/web/tests/e2e/wiki-management.spec.ts`.

### Implementation for User Story 2

- [ ] T030 [US2] Implement `GET/POST /wiki/pages` in `apps/api/app/routers/wiki.py`.
- [ ] T031 [US2] Implement `GET/PUT/DELETE /wiki/pages/{slug}` in `apps/api/app/routers/wiki.py`.
- [ ] T032 [US2] Implement page validation and lint issue types in `apps/api/app/wiki/validator.py`.
- [ ] T033 [US2] Implement backlinks and broken-link detection in `apps/api/app/wiki/links.py`.
- [ ] T034 [US2] Implement `POST /wiki/lint` and `POST /wiki/reindex` in `apps/api/app/routers/wiki.py`.
- [ ] T035 [US2] Register MCP tools `wiki_list_pages`, `wiki_read_page`, `wiki_create_page`, `wiki_update_page`, `wiki_delete_page`, `wiki_lint`, and `wiki_reindex` in `apps/api/app/mcp_server.py`.
- [ ] T036 [US2] Build Wiki Explorer page in `apps/web/app/wiki/page.tsx` using real API data.
- [ ] T037 [US2] Build Wiki Page editor in `apps/web/app/wiki/[...slug]/page.tsx` with markdown/frontmatter editing.
- [ ] T038 [US2] Add wiki components `wiki-page-list.tsx`, `wiki-editor.tsx`, `frontmatter-panel.tsx`, `backlinks-panel.tsx`, and `lint-panel.tsx`.
- [ ] T039 [US2] Ensure create/update/delete UI triggers reindex/graph refresh and displays audit log result.
- [ ] T040 [US2] Add empty wiki state that offers initialize/create/import actions without fake pages.

**Checkpoint**: Wiki management is usable independently.

---

## Phase 4: User Story 1 - Ask Anything From Verified Wiki Evidence (Priority: P1) MVP

**Goal**: Users can ask natural-language questions and get cited, evidence-aware answers.

**Independent Test**: Ask questions against a seeded wiki and verify citations, confidence, and missing-evidence disclosure.

### Tests for User Story 1

- [ ] T041 [P] [US1] Write retrieval unit tests in `apps/api/tests/ask/test_retrieval.py`.
- [ ] T042 [P] [US1] Write answer contract tests in `apps/api/tests/contracts/test_ask.py` requiring citations or missing-evidence disclosure.
- [ ] T043 [P] [US1] Write Playwright ask flow in `apps/web/tests/e2e/ask-anything.spec.ts`.

### Implementation for User Story 1

- [ ] T044 [US1] Implement markdown chunking and citation mapping in `apps/api/app/agents/retrieval.py`.
- [ ] T045 [US1] Implement vector/keyword hybrid retrieval in `apps/api/app/wiki/search_index.py`.
- [ ] T046 [US1] Implement LangGraph ask workflow in `apps/api/app/agents/ask_graph.py`.
- [ ] T047 [US1] Implement citation and confidence policy in `apps/api/app/agents/citations.py`.
- [ ] T048 [US1] Implement `POST /ask` route in `apps/api/app/routers/ask.py`.
- [ ] T049 [US1] Register MCP tool `wiki_ask` and prompt `career_evidence_answer` in `apps/api/app/mcp_server.py`.
- [ ] T050 [US1] Build Ask page in `apps/web/app/ask/page.tsx`.
- [ ] T051 [US1] Build answer components `answer-panel.tsx`, `citation-list.tsx`, `confidence-badge.tsx`, and `save-query-button.tsx`.
- [ ] T052 [US1] Implement saved query page creation in `apps/api/app/agents/save_query.py` and UI action.
- [ ] T053 [US1] Add missing-evidence and conflicting-evidence UI states.

**Checkpoint**: MVP is functional: real wiki CRUD plus cited ask-anything.

---

## Phase 5: User Story 3 - Real Graph Viewer (Priority: P2)

**Goal**: Users can visually explore a graph generated from actual wiki data.

**Independent Test**: Seed linked pages, open graph, filter nodes, click a node, and verify real page details appear.

### Tests for User Story 3

- [ ] T054 [P] [US3] Write graph builder tests in `packages/wiki-core/tests/graph.test.ts`.
- [ ] T055 [P] [US3] Write API contract tests for `/wiki/graph` in `apps/api/tests/contracts/test_graph.py`.
- [ ] T056 [P] [US3] Write Playwright graph flow in `apps/web/tests/e2e/graph-view.spec.ts`.

### Implementation for User Story 3

- [ ] T057 [US3] Implement graph extraction from wikilinks/frontmatter in `packages/wiki-core/src/graph/buildGraph.ts`.
- [ ] T058 [US3] Implement Python graph service in `apps/api/app/wiki/graph.py`.
- [ ] T059 [US3] Implement `GET /wiki/graph` in `apps/api/app/routers/wiki.py`.
- [ ] T060 [US3] Register MCP resource `wiki://graph` and tool `wiki_get_graph` in `apps/api/app/mcp_server.py`.
- [ ] T061 [US3] Build graph route in `apps/web/app/graph/page.tsx`.
- [ ] T062 [US3] Build Sigma.js components `graph-canvas.tsx`, `graph-filters.tsx`, `node-detail-panel.tsx`, and `graph-empty-state.tsx`.
- [ ] T063 [US3] Add graph filtering by type, tag, confidence, provider, and career value.
- [ ] T064 [US3] Add click-to-open wiki page and edit navigation from graph node details.
- [ ] T065 [US3] Add performance test fixture for 500 nodes / 1,500 edges in `packages/test-fixtures/wiki-large`.

**Checkpoint**: Graph view is real-data-backed and beautiful enough for daily exploration.

---

## Phase 6: User Story 4 - GitHub, Vercel, Cloudflare Sync (Priority: P2)

**Goal**: Users can sync real source metadata into raw archives and proposed wiki changes safely.

**Independent Test**: Run preview sync fixtures for all providers, inspect raw/proposed changes, apply selected changes, and verify no secrets persist.

### Tests for User Story 4

- [ ] T066 [P] [US4] Write connector redaction tests in `apps/api/tests/sources/test_redaction.py`.
- [ ] T067 [P] [US4] Write GitHub connector fixture tests in `apps/api/tests/sources/test_github_sync.py`.
- [ ] T068 [P] [US4] Write Vercel connector fixture tests in `apps/api/tests/sources/test_vercel_sync.py`.
- [ ] T069 [P] [US4] Write Cloudflare connector fixture tests in `apps/api/tests/sources/test_cloudflare_sync.py`.
- [ ] T070 [P] [US4] Write Playwright sync center flow in `apps/web/tests/e2e/source-sync.spec.ts`.

### Implementation for User Story 4

- [ ] T071 [US4] Implement source connector interface in `apps/api/app/connectors/base.py`.
- [ ] T072 [US4] Implement GitHub connector in `apps/api/app/connectors/github.py` for profile, repos, READMEs, languages, topics, and workflow metadata.
- [ ] T073 [US4] Implement Vercel connector in `apps/api/app/connectors/vercel.py` for projects, deployments, domains, and frameworks.
- [ ] T074 [US4] Implement Cloudflare connector in `apps/api/app/connectors/cloudflare.py` for zones, DNS, Workers, Pages, and safe metadata.
- [ ] T075 [US4] Implement raw archive writer in `apps/api/app/services/raw_archive.py` with sha256 frontmatter.
- [ ] T076 [US4] Implement proposed change generator in `apps/api/app/services/proposed_changes.py`.
- [ ] T077 [US4] Implement sync run orchestration in `apps/api/app/services/sync_runner.py`.
- [ ] T078 [US4] Implement `/sources/{provider}/sync`, `/sync-runs/{id}`, and `/proposed-changes/apply` routes in `apps/api/app/routers/sources.py`.
- [ ] T079 [US4] Register MCP tools `github_sync`, `vercel_sync`, `cloudflare_sync`, and `sync_apply_changes`.
- [ ] T080 [US4] Build Source Sync Center in `apps/web/app/sources/page.tsx`.
- [ ] T081 [US4] Build provider pages `apps/web/app/sources/github/page.tsx`, `vercel/page.tsx`, and `cloudflare/page.tsx`.
- [ ] T082 [US4] Build diff preview and approval components `sync-run-panel.tsx`, `proposed-change-list.tsx`, and `redaction-warning.tsx`.

**Checkpoint**: Source sync can preview and apply real changes without secrets.

---

## Phase 7: User Story 5 - Career Intelligence (Priority: P3)

**Goal**: Users can generate career summaries, opportunity matches, resume bullets, and skill-gap analysis from verified evidence.

**Independent Test**: Paste a job description and verify cited matches/gaps/recommendations.

### Tests for User Story 5

- [ ] T083 [P] [US5] Write career claim extraction tests in `apps/api/tests/career/test_claims.py`.
- [ ] T084 [P] [US5] Write opportunity match tests in `apps/api/tests/career/test_opportunity_match.py`.
- [ ] T085 [P] [US5] Write Playwright career flow in `apps/web/tests/e2e/career-intelligence.spec.ts`.

### Implementation for User Story 5

- [ ] T086 [US5] Implement career evidence scanner in `apps/api/app/agents/career_evidence.py`.
- [ ] T087 [US5] Implement skill strength/gap analyzer in `apps/api/app/agents/skill_analysis.py`.
- [ ] T088 [US5] Implement opportunity matching workflow in `apps/api/app/agents/opportunity_match.py`.
- [ ] T089 [US5] Implement evidence-only resume generator in `apps/api/app/agents/resume_generator.py`.
- [ ] T090 [US5] Implement `/career/skills`, `/career/opportunity-match`, and `/career/resume` routes in `apps/api/app/routers/career.py`.
- [ ] T091 [US5] Register MCP tools `career_analyze_skills`, `career_match_opportunity`, and `career_generate_resume` plus prompts.
- [ ] T092 [US5] Build Career dashboard in `apps/web/app/career/page.tsx`.
- [ ] T093 [US5] Build Resume and Opportunity pages in `apps/web/app/career/resume/page.tsx` and `apps/web/app/career/opportunities/page.tsx`.
- [ ] T094 [US5] Build evidence components `career-claim-card.tsx`, `skill-gap-list.tsx`, `opportunity-match-report.tsx`, and `resume-bullet-list.tsx`.

**Checkpoint**: Career intelligence works from verified wiki evidence only.

---

## Phase 8: Polish & Cross-Cutting Quality

**Purpose**: Security hardening, docs, deployment, accessibility, and final validation.

- [ ] T095 [P] Add accessibility checks for primary pages in `apps/web/tests/e2e/accessibility.spec.ts`.
- [ ] T096 [P] Add secret persistence regression test scanning wiki/raw/log/index/vector fixture outputs in `apps/api/tests/security/test_no_secret_persistence.py`.
- [ ] T097 Add loading, error, and empty states across ask, wiki, graph, sources, and career screens.
- [ ] T098 Add settings page in `apps/web/app/settings/page.tsx` for wiki root, provider status, index status, and privacy policy.
- [ ] T099 Add deployment docs in `docs/deployment.md` for local, Vercel frontend, API backend, and Cloudflare DNS.
- [ ] T100 Add operator docs in `docs/operations.md` for backup, restore, reindex, lint, and source sync troubleshooting.
- [ ] T101 Run full verification: `pnpm lint`, `pnpm test`, `pnpm e2e`, and `pytest apps/api/tests -q`.
- [ ] T102 Remove any remaining placeholder UI and verify no-mock-data policy test passes.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 Setup**: no dependencies.
- **Phase 2 Foundational**: depends on Phase 1 and blocks all user stories.
- **Phase 3 US2 Wiki Management**: starts after Phase 2; required before full ask/graph/source flows.
- **Phase 4 US1 Ask Anything**: starts after Phase 2; benefits from US2 but can be tested with fixtures.
- **Phase 5 US3 Graph Viewer**: depends on wiki parsing/link extraction from Phase 2 and real pages from US2 fixtures.
- **Phase 6 US4 Source Sync**: depends on raw archive, proposed changes, redaction, audit, and wiki write services.
- **Phase 7 US5 Career Intelligence**: depends on ask/retrieval and enough evidence pages from US2/US4.
- **Phase 8 Polish**: depends on desired stories being complete.

### MVP Strategy

1. Complete Phase 1 and Phase 2.
2. Complete Phase 3 (US2 wiki management).
3. Complete Phase 4 (US1 ask-anything).
4. Stop and validate MVP: create pages, ask questions, verify citations, and confirm no mock data.

### Parallel Opportunities

- T004-T009 can run in parallel after T001-T003.
- T010-T012 can run in parallel before service implementation begins.
- US2 tests T027-T029 can be written in parallel before T030-T040.
- Connector fixture tests T067-T069 can run in parallel because each provider is isolated.
- UI components within a story can be parallelized once route contracts are stable.

### Required Verification Gates

- No production UI may contain hardcoded career/project/source data.
- Every ask answer must cite evidence or disclose missing evidence.
- Every sync path must pass secret redaction tests.
- Every wiki write must update index/log and maintain parsable frontmatter.
- Graph output must be generated from real wiki content only.
