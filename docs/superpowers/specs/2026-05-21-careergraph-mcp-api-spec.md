# CareerGraph Wiki MCP-UI API Specification

**Version:** 1.0.0  
**Date:** 2026-05-21  
**Status:** Approved  
**Streams:** Stream A (Remote Agent Framework) ↔ Stream B (Core Frontend)

---

## 1. Architecture Overview

### 1.1 System Context

```
┌─────────────────────────────────────────────────────────────────────────┐
│  Stream A: Remote Agent Framework (This Workspace)                      │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  FastAPI Backend (/apps/api)                                      │  │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐   │  │
│  │  │ Remote Agent    │  │ Knowledge Graph │  │ MCP-UI          │   │  │
│  │  │ Orchestrator    │  │ Connector       │  │ Connector       │   │  │
│  │  │ + LangGraph     │  │ (JSON RAG)      │  │ (Wiki Search)   │   │  │
│  │  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘   │  │
│  │           │                    │                    │             │  │
│  │  ┌────────▼────────────────────▼────────────────────▼────────┐   │  │
│  │  │                    API Router Layer                        │   │  │
│  │  │         /api/v1/ask, /api/v1/graph, /api/v1/wiki          │   │  │
│  │  └─────────────────────────┬──────────────────────────────────┘   │  │
│  │                            │                                       │  │
│  │  ┌─────────────────────────▼──────────────────────────────────┐   │  │
│  │  │              OAuth2/JWT Auth Middleware                     │   │  │
│  │  │         Validates: Authorization: Bearer sk-...            │   │  │
│  │  └─────────────────────────────────────────────────────────────┘   │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│                                                                          │
│  Deployed: Vercel Fluid Compute (Python 3.13+)                          │
│  URL: https://careergraph-api.example.com                               │
└──────────────────────────────────────────────────────────────────────────┘
                                   │
                                   │ HTTP REST + JWT Bearer
                                   │ Authorization: Bearer sk-careergraph-<secret>
                                   ▼
┌──────────────────────────────────────────────────────────────────────────┐
│  Stream B: Core Frontend (Google AI Studio Side)                         │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Next.js 15 + React 19                                            │  │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐   │  │
│  │  │ UI Components   │  │ Animation Layer │  │ API Client      │   │  │
│  │  │ (Shadcn/UI)     │  │ (Framer Motion) │  │ (fetch + SWR)   │   │  │
│  │  └─────────────────┘  └─────────────────┘  └─────────────────┘   │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│                                                                          │
│  Deployed: Vercel (Next.js)                                             │
│  URL: https://careergraph.example.com                                   │
└──────────────────────────────────────────────────────────────────────────┘
```

### 1.2 Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **Communication** | HTTP REST API | Standard, well-documented, easy for parallel dev |
| **Authentication** | Static API Key (Bearer) | No 3rd party OAuth, simple for dev, upgradeable |
| **Data Storage** | JSON files + Markdown | Git-friendly, portable, no DB dependencies |
| **API Versioning** | URL path (`/v1/`) | Clear contract, easy to version |
| **Deployment** | Separate (Stream A + Stream B) | Independent scaling, deployment, teams |

---

## 2. API Contract (OpenAPI 3.0)

### 2.1 Authentication

All API requests require authentication via header:

```
Authorization: Bearer sk-careergraph-<secret>
```

**Configuration:**
- Stream A: `API_KEY` environment variable
- Stream B: `CAREERGRAPH_API_KEY` environment variable

**Validation Logic:**
```python
# Stream A: apps/api/app/auth/api_key.py
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

async def validate_api_key(
    creds: HTTPAuthorizationCredentials = Security(security)
) -> str:
    expected_key = os.getenv("API_KEY")
    if not expected_key:
        raise HTTPException(500, "API_KEY not configured")
    
    if creds.credentials != expected_key:
        raise HTTPException(401, "Invalid API key")
    
    return creds.credentials
```

### 2.2 Endpoints

#### ASCII Endpoint Map

```
┌─────────────────────────────────────────────────────────────────────────┐
│ API Endpoints (Base: /api/v1)                                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌─── ASK ENDPOINTS ───────────────────────────────────────────────┐   │
│  │                                                                   │   │
│  │  POST   /ask              Ask a question                         │   │
│  │           ├─ Request: { question, section_id, context_tags? }    │   │
│  │           └─ Response: { answer, citations, confidence, ... }    │   │
│  │                                                                   │   │
│  │  POST   /ask/stream       Stream answer (SSE)                    │   │
│  │           ├─ Request: { question, section_id, context_tags? }    │   │
│  │           └─ Response: StreamEvent[]                            │   │
│  │                                                                   │   │
│  └───────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  ┌─── GRAPH ENDPOINTS ─────────────────────────────────────────────┐   │
│  │                                                                   │   │
│  │  GET    /graph/nodes      Get all nodes                          │   │
│  │           └─ Response: { nodes: Node[], edges: Edge[] }          │   │
│  │                                                                   │   │
│  │  GET    /graph/nodes/:id  Get node by ID                         │   │
│  │           └─ Response: Node                                      │   │
│  │                                                                   │   │
│  │  GET    /graph/search?q=:query                                   │   │
│  │           ├─ Params: { q, type?, limit? }                        │   │
│  │           └─ Response: { nodes: Node[], edges: Edge[] }          │   │
│  │                                                                   │   │
│  │  GET    /graph/analyze                                           │   │
│  │           ├─ Params: { node_id }                                 │   │
│  │           └─ Response: { connected_nodes, paths, metrics }       │   │
│  │                                                                   │   │
│  └───────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  ┌─── WIKI ENDPOINTS ──────────────────────────────────────────────┐   │
│  │                                                                   │   │
│  │  GET    /wiki             List all pages                         │   │
│  │           └─ Response: WikiPage[]                                │   │
│  │                                                                   │   │
│  │  GET    /wiki/:path       Get page content                       │   │
│  │           └─ Response: { path, content, metadata }               │   │
│  │                                                                   │   │
│  │  POST   /wiki             Create page                            │   │
│  │           ├─ Request: { path, content, metadata? }               │   │
│  │           └─ Response: WikiPage                                  │   │
│  │                                                                   │   │
│  │  PUT    /wiki/:path       Update page                            │   │
│  │           ├─ Request: { content, metadata? }                     │   │
│  │           └─ Response: WikiPage                                  │   │
│  │                                                                   │   │
│  │  DELETE /wiki/:path       Delete page                            │   │
│  │           └─ Response: { success: boolean }                      │   │
│  │                                                                   │   │
│  └───────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  ┌─── CAREER ENDPOINTS ────────────────────────────────────────────┐   │
│  │                                                                   │   │
│  │  GET    /career/analysis                                         │   │
│  │           └─ Response: { skills, projects, experience, gaps }    │   │
│  │                                                                   │   │
│  │  GET    /career/skills                                           │   │
│  │           └─ Response: Skill[]                                   │   │
│  │                                                                   │   │
│  │  GET    /career/timeline                                         │   │
│  │           └─ Response: TimelineEvent[]                           │   │
│  │                                                                   │   │
│  └───────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  ┌─── SOURCES ENDPOINTS ───────────────────────────────────────────┐   │
│  │                                                                   │   │
│  │  GET    /sources          List sources                           │   │
│  │           └─ Response: Source[]                                  │   │
│  │                                                                   │   │
│  │  POST   /sources/sync     Sync all sources                       │   │
│  │           └─ Response: { status, synced, failed }                │   │
│  │                                                                   │
│  │  POST   /sources/:id/sync Sync specific source                   │   │
│  │           └─ Response: { status, items_synced }                  │   │
│  │                                                                   │   │
│  └───────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  ┌─── HEALTH & STATUS ─────────────────────────────────────────────┐   │
│  │                                                                   │   │
│  │  GET    /health           Health check                           │   │
│  │           └─ Response: { status: "ok", version }                 │   │
│  │                                                                   │   │
│  │  GET    /ready            Readiness check                        │   │
│  │           └─ Response: { status: "ready" \| "not_ready" }        │   │
│  │                                                                   │   │
│  └───────────────────────────────────────────────────────────────────┘   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.3 Request/Response Schemas

#### POST /api/v1/ask

**Request:**
```json
{
  "question": "What Python skills do I have?",
  "section_id": "ask",
  "context_tags": ["skills", "python"]
}
```

**Response (Success 200):**
```json
{
  "answer": "Based on your knowledge graph, you have Python skills with 5 years of experience...",
  "citations": [
    {
      "path": "data/graph/knowledge_graph.json",
      "title": "Python Skill Node",
      "excerpt": "Python - confidence: 0.95, years_experience: 5",
      "confidence": 0.95
    }
  ],
  "confidence": 0.87,
  "missingEvidence": [],
  "conflictingEvidence": [],
  "routingPath": "LOCAL_NVIDIA",
  "latencyMs": 234,
  "tokensUsed": 156,
  "cost": 0.0156
}
```

**Response (Error 400):**
```json
{
  "error": {
    "code": "INVALID_REQUEST",
    "message": "Question is required",
    "details": {
      "field": "question",
      "reason": "required"
    }
  }
}
```

**Response (Error 401):**
```json
{
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Invalid or missing API key"
  }
}
```

#### GET /api/v1/graph/search

**Request:**
```
GET /api/v1/graph/search?q=python&type=skill&limit=10
```

**Response (Success 200):**
```json
{
  "query": "python",
  "filters": {
    "type": "skill",
    "limit": 10
  },
  "nodes": [
    {
      "id": "skill_python",
      "type": "skill",
      "properties": {
        "name": "Python",
        "confidence": 0.95,
        "years_experience": 5,
        "level": "expert"
      }
    }
  ],
  "edges": [],
  "total": 1
}
```

---

## 3. Data Flow

### 3.1 Ask Question Flow

```
┌─────────┐     ┌─────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│ Stream B│     │  Auth   │     │  Router  │     │Orchestrator│    │ Connectors│
│ (Client)│     │ Middleware │   │  Layer   │     │(LangGraph) │    │           │
└────┬────┘     └────┬────┘     └────┬─────┘     └────┬─────┘     └────┬─────┘
     │               │               │                │               │
     │ POST /ask     │               │                │               │
     │──────────────►│               │                │               │
     │               │               │                │               │
     │               │ Validate API  │                │               │
     │               │ Key           │                │               │
     │               │──────────────►│                │               │
     │               │               │                │               │
     │               │               │ Route to Ask  │                │
     │               │               │ Workflow      │                │
     │               │               │───────────────►                │
     │               │               │                │               │
     │               │               │                │ Retrieve Context
     │               │               │                │──────────────►│
     │               │               │                │               │
     │               │               │                │ Graph + MCP-UI
     │               │               │                │◄──────────────│
     │               │               │                │               │
     │               │               │                │ LLM Call      │
     │               │               │                │ (if enabled)  │
     │               │               │                │               │
     │               │               │ Response      │               │
     │               │               │◄───────────────│               │
     │               │               │                │               │
     │ 200 OK        │               │                │               │
     │◄──────────────┼───────────────┼────────────────┼───────────────│
     │               │               │                │               │
```

### 3.2 Data Retrieval Chain

```
User Query
    │
    ▼
┌─────────────────────────────────────────┐
│ 1. Remote Agent Orchestrator            │
│    - Determine routing path             │
│    - REMOTE → NVIDIA → FALLBACK         │
└────────────────┬────────────────────────┘
                 │
                 ▼
    ┌────────────────────────────┐
    │ 2. Context Retrieval       │
    │    ┌──────────────────┐    │
    │    │ Graph Connector  │    │
    │    │ - Search nodes   │    │
    │    │ - Search edges   │    │
    │    │ - Format context │    │
    │    └──────────────────┘    │
    │    ┌──────────────────┐    │
    │    │ MCP-UI Connector │    │
    │    │ - Search wiki    │    │
    │    │ - UI state       │    │
    │    └──────────────────┘    │
    └─────────────┬──────────────┘
                  │
                  ▼
    ┌────────────────────────────┐
    │ 3. LLM Processing          │
    │    - NVIDIA API (if set)   │
    │    - Remote endpoint       │
    │    - Fallback response     │
    └─────────────┬──────────────┘
                  │
                  ▼
    ┌────────────────────────────┐
    │ 4. Telemetry Logging       │
    │    - Log request           │
    │    - Track tokens/cost     │
    │    - Audit trail           │
    └─────────────┬──────────────┘
                  │
                  ▼
              Response
```

---

## 4. Integration Points

### 4.1 Stream A → Stream B Dependencies

| What Stream B Needs | Provided By | Format |
|---------------------|-------------|--------|
| API Base URL | Environment | `CAREERGRAPH_API_URL` |
| API Key | Environment | `CAREERGRAPH_API_KEY` |
| OpenAPI Spec | Stream A | `/api/docs` or `/api/openapi.json` |
| Error Codes | This Spec | See Section 5 |

### 4.2 Stream B → Stream A Dependencies

| What Stream A Needs | Provided By | Format |
|---------------------|-------------|--------|
| User Identity | Stream B | JWT claims (if using OAuth later) |
| Request Context | Stream B | Headers, section_id |
| Frontend Config | Stream B | Environment variables |

### 4.3 Shared Configuration

Both streams should share:
- API version (`v1`)
- Error code format
- Date format (ISO 8601)
- Pagination style (offset/limit)

---

## 5. Error Handling

### 5.1 Error Code Catalog

```
┌──────────────────────────────────────────────────────────────────────┐
│ Error Codes                                                          │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│ 400 Bad Request                                                      │
│   INVALID_REQUEST        - Missing or malformed required field       │
│   INVALID_FORMAT         - Field format validation failed            │
│   PARAM_OUT_OF_RANGE   - Parameter exceeds allowed range             │
│                                                                      │
│ 401 Unauthorized                                                     │
│   UNAUTHORIZED           - Missing or invalid API key                │
│   API_KEY_EXPIRED        - API key has expired                       │
│                                                                      │
│ 403 Forbidden                                                        │
│   ACCESS_DENIED          - Valid key, insufficient permissions       │
│   RATE_LIMIT_EXCEEDED  - Too many requests                           │
│                                                                      │
│ 404 Not Found                                                        │
│   RESOURCE_NOT_FOUND     - Requested resource doesn't exist          │
│   ENDPOINT_NOT_FOUND     - Unknown API endpoint                      │
│                                                                      │
│ 409 Conflict                                                         │
│   RESOURCE_EXISTS        - Resource already exists (on create)       │
│   CONCURRENT_MODIFICATION - Resource modified by another request    │
│                                                                      │
│ 500 Internal Server Error                                            │
│   INTERNAL_ERROR         - Unexpected server error                   │
│   DATABASE_ERROR         - Data store operation failed               │
│   LLM_ERROR              - AI/LLM service error                      │
│                                                                      │
│ 503 Service Unavailable                                              │
│   SERVICE_UNAVAILABLE    - Service temporarily unavailable           │
│   MAINTENANCE            - Scheduled maintenance                     │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

### 5.2 Error Response Format

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable message",
    "details": {
      "field": "field_name",
      "reason": "specific_reason"
    },
    "requestId": "req_abc123",
    "timestamp": "2026-05-21T12:34:56.789Z"
  }
}
```

---

## 6. Environment Variables

### 6.1 Stream A (Remote Agent Framework)

```bash
# Required
API_KEY="sk-careergraph-<secret>"
NVIDIA_API_KEY="nvapi-xxx"  # Optional, for AI features

# Optional
REMOTE_AGENT_ENDPOINT=""    # If using remote MCP
REMOTE_AGENT_TOKEN=""
NVIDIA_MODEL="meta/llama-3.1-70b-instruct"
AI_BUDGET_DAILY="5.00"
FORCE_DEMO_MODE="false"

# Data paths
WIKI_ROOT="./wiki"
GRAPH_PATH="data/graph/knowledge_graph.json"
TELEMETRY_LOG="data/telemetry.jsonl"
```

### 6.2 Stream B (Core Frontend)

```bash
# Required
CAREERGRAPH_API_URL="http://localhost:8000"  # or production URL
CAREERGRAPH_API_KEY="sk-careergraph-<secret>"

# Optional
NEXT_PUBLIC_API_URL="/api"  # If using Next.js rewrites
```

---

## 7. Testing Strategy

### 7.1 Contract Testing

Stream A provides OpenAPI spec at `/api/openapi.json`. Stream B can use:
- `openapi-typescript-codegen` to generate types
- `vitest` + `@vitest/spy` to mock API calls
- `msw` (Mock Service Worker) for request mocking

### 7.2 Integration Testing

```bash
# Stream A: Test API endpoints
cd apps/api
python -m pytest tests/test_remote_agent_integration.py -v

# Stream B: Test frontend with mocked API
cd apps/web
npm test
```

---

## 8. Deployment Checklist

### Stream A (Remote Agent Framework)

- [ ] Set `API_KEY` environment variable
- [ ] Configure `NVIDIA_API_KEY` (optional)
- [ ] Deploy to Vercel Fluid Compute
- [ ] Verify `/api/health` endpoint
- [ ] Test with `curl` or Postman

### Stream B (Core Frontend)

- [ ] Set `CAREERGRAPH_API_URL` to Stream A URL
- [ ] Set `CAREERGRAPH_API_KEY` to match Stream A
- [ ] Deploy to Vercel
- [ ] Test API connectivity
- [ ] Verify UI animations and transitions

---

## Appendix A: ASCII Art Endpoint Reference

```
┌─────────────────────────────────────────────────────────────────────────┐
│ COMPLETE API REFERENCE                                                  │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│ BASE: https://careergraph-api.example.com/api/v1                      │
│ AUTH: Authorization: Bearer sk-careergraph-<secret>                    │
│                                                                         │
│ ┌─────────────────────────────────────────────────────────────────┐    │
│ │ ASK                                                             │    │
│ │─────────────────────────────────────────────────────────────────│    │
│ │ POST /ask         Ask question                                  │    │
│ │ POST /ask/stream  Stream answer (SSE)                           │    │
│ └─────────────────────────────────────────────────────────────────┘    │
│                                                                         │
│ ┌─────────────────────────────────────────────────────────────────┐    │
│ │ GRAPH                                                           │    │
│ │─────────────────────────────────────────────────────────────────│    │
│ │ GET  /graph/nodes        Get all nodes                          │    │
│ │ GET  /graph/nodes/:id    Get node by ID                         │    │
│ │ GET  /graph/search       Search nodes (q, type, limit)          │    │
│ │ GET  /graph/analyze      Analyze node connections               │    │
│ └─────────────────────────────────────────────────────────────────┘    │
│                                                                         │
│ ┌─────────────────────────────────────────────────────────────────┐    │
│ │ WIKI                                                            │    │
│ │─────────────────────────────────────────────────────────────────│    │
│ │ GET    /wiki             List pages                             │    │
│ │ GET    /wiki/:path       Get page                               │    │
│ │ POST   /wiki             Create page                            │    │
│ │ PUT    /wiki/:path       Update page                            │    │
│ │ DELETE /wiki/:path       Delete page                            │    │
│ └─────────────────────────────────────────────────────────────────┘    │
│                                                                         │
│ ┌─────────────────────────────────────────────────────────────────┐    │
│ │ CAREER                                                          │    │
│ │─────────────────────────────────────────────────────────────────│    │
│ │ GET /career/analysis     Get career analysis                    │    │
│ │ GET /career/skills       Get skills list                        │    │
│ │ GET /career/timeline     Get timeline events                    │    │
│ └─────────────────────────────────────────────────────────────────┘    │
│                                                                         │
│ ┌─────────────────────────────────────────────────────────────────┐    │
│ │ SOURCES                                                         │    │
│ │─────────────────────────────────────────────────────────────────│    │
│ │ GET    /sources          List sources                           │    │
│ │ POST   /sources/sync     Sync all sources                       │    │
│ │ POST   /sources/:id/sync Sync specific source                  │    │
│ └─────────────────────────────────────────────────────────────────┘    │
│                                                                         │
│ ┌─────────────────────────────────────────────────────────────────┐    │
│ │ HEALTH                                                          │    │
│ │─────────────────────────────────────────────────────────────────│    │
│ │ GET /health    Health check                                     │    │
│ │ GET /ready     Readiness check                                  │    │
│ └─────────────────────────────────────────────────────────────────┘    │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

**Document History:**

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-05-21 | CareerGraph Team | Initial specification |
