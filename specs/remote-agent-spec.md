# Remote Agent Specification
## Knowledge Graph Query Agent

### Overview

This specification defines a **Remote Agent** that queries the CareerGraph Knowledge Graph to answer user questions about repositories, projects, deployments, and infrastructure. The agent uses the synced wiki content (GitHub repos, Vercel projects, Cloudflare resources) as its knowledge base.

### Architecture

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   User UI   │────▶│  Remote Agent    │────▶│ Knowledge Graph │
│  (Question) │     │  (Query Engine)  │     │   (Wiki Data)   │
└─────────────┘     └──────────────────┘     └─────────────────┘
                           │
                           ▼
                    ┌──────────────────┐
                    │   MCP Tools      │
                    │ - get_repos      │
                    │ - get_graph      │
                    │ - search_wiki    │
                    └──────────────────┘
```

### Agent Capabilities

The remote agent can answer questions about:

1. **GitHub Repositories**
   - Repository metadata (stars, forks, languages, topics)
   - Repository status (active/archived)
   - Technology stack analysis

2. **Vercel Projects**
   - Deployment status
   - Project frameworks
   - Production URLs

3. **Cloudflare Resources**
   - Workers and their configurations
   - DNS zones
   - Account resources

4. **Knowledge Graph Relationships**
   - Dependencies between repos
   - Project connections
   - Technology correlations

### API Endpoints

#### Query Endpoint

```http
POST /api/agent/query
Content-Type: application/json

{
  "question": "Which repositories use Python?",
  "context": {
    "section": "repositories",
    "filters": {
      "types": ["repo"],
      "tags": ["python"]
    }
  }
}
```

#### Response Format

```json
{
  "answer": "Found 45 repositories using Python...",
  "sources": [
    {
      "slug": "repos/example-repo",
      "title": "example-repo",
      "relevance": 0.95
    }
  ],
  "confidence": 0.92,
  "latencyMs": 234
}
```

### MCP Tools

The agent exposes the following MCP tools:

#### `get_repos`
Fetch repositories matching criteria.
```json
{
  "name": "get_repos",
  "arguments": {
    "language": "Python",
    "tags": ["api", "backend"],
    "status": "active"
  }
}
```

#### `get_graph`
Fetch knowledge graph nodes and edges.
```json
{
  "name": "get_graph",
  "arguments": {
    "types": ["repo", "vercel_project"],
    "tags": ["python", "typescript"]
  }
}
```

#### `search_wiki`
Search wiki pages by content.
```json
{
  "name": "search_wiki",
  "arguments": {
    "query": "API endpoints",
    "limit": 10
  }
}
```

#### `get_project_details`
Get detailed information about a specific project.
```json
{
  "name": "get_project_details",
  "arguments": {
    "slug": "repos/repository-name"
  }
}
```

### Environment Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `AGENT_HOST` | Remote agent host | `localhost` |
| `AGENT_PORT` | Remote agent port | `8080` |
| `KNOWLEDGE_GRAPH_URL` | URL to wiki graph endpoint | `http://localhost:8000/wiki/graph` |
| `WIKI_ROOT` | Path to wiki directory | `/wiki` |
| `EMBEDDING_MODEL` | Model for embeddings | `nvidia/nv-embedqa-e5-v5` |
| `LLM_MODEL` | LLM model for responses | `nvidia/llama-3.1-70b-instruct` |

### Request Flow

1. **User submits question** via UI
2. **UI sends to Remote Agent** at `/api/agent/query`
3. **Agent parses question** using LLM
4. **Agent queries Knowledge Graph** via MCP tools
5. **Agent synthesizes answer** with citations
6. **UI displays answer** with source links

### Example Queries

#### Query 1: Repository Search
```
Question: "Show me all Python repositories with more than 10 stars"
Agent Actions:
  1. Call get_repos(language="Python")
  2. Filter results by stargazers_count > 10
  3. Return sorted list with metadata
```

#### Query 2: Project Status
```
Question: "Which Vercel projects are using Next.js?"
Agent Actions:
  1. Call get_graph(types=["vercel_project"])
  2. Filter by framework === "Next.js"
  3. Return project names and URLs
```

#### Query 3: Infrastructure Overview
```
Question: "What Cloudflare workers do I have?"
Agent Actions:
  1. Call get_graph(types=["cloudflare_worker"])
  2. Return worker names and statuses
```

### Telemetry

Each query logs:
- `timestamp`: ISO 8601 timestamp
- `question`: User's original question
- `tools_used`: Array of MCP tools called
- `nodes_queried`: Count of knowledge graph nodes accessed
- `answer_length`: Length of generated answer
- `latency_ms`: Total response time
- `confidence`: Agent's confidence score (0-1)

### Error Handling

| Error | Response |
|-------|----------|
| Knowledge graph unavailable | Return cached data + warning |
| LLM timeout (>30s) | Return partial results |
| No matching results | "No results found" with suggestions |
| Invalid query | Prompt for clarification |

### Security

- All queries are rate-limited per IP
- API key required for remote access
- Knowledge graph is read-only
- No write operations allowed via agent

### Related Documents

- [[AI Agent Orchestration Specification]] - Parent orchestration layer
- [[MCP Server]] - MCP protocol details
- [[Knowledge Graph]] - Graph structure and schema
