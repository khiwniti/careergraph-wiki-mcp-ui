---
title: AI Agent Orchestration Specification
type: spec
tags: [ai, agent, orchestration, mcp, spec]
provider: internal
status: active
synced_at: 2026-05-20T00:00:00
---

# AI Agent Orchestration Specification (v1)

## Overview

This specification defines the orchestration layer for the MCP-UI Portfolio. It enables the portfolio to dynamically route queries to the most appropriate AI agent, whether hosted locally, accessed via managed APIs (like Gemini or NVIDIA), or hosted completely remotely (e.g., an external MCP-compatible agent endpoint).

## Principles

1. **Resilience First (Demo Mode):** AI is a progressive enhancement. If an agent fails, times out, or exhausts the budget cap, the orchestrator seamlessly degrades to prerecorded responses.

2. **Pluggable Architecture:** Agents are registered dynamically based on environment configuration. This allows the portfolio to switch from an embedded Gemini model to a remote custom LangGraph/RAG agent simply by changing environment variables.

3. **Section-Scoped Personas:** Every query is contextualized by the UI section it originated from. The orchestrator delegates the query to an agent provisioned with that specific section's persona and subset of MCP tools.

4. **Budget & Rate Limiting:** All requests flow through a central budget/rate-limit middleware before hitting any remote inference endpoints.

## Orchestration Architecture

### 1. The Gateway (`/api/ask-section`)

The entry point from the UI. It receives `sectionId` and the user's `prompt`.

- Extracts user IP for rate-limiting.
- Invokes Budget bounds checking.
- Calls the **Agent Router**.

### 2. The Agent Router (`lib/agents/orchestrator.ts`)

Responsible for deciding *where* the query goes.

- Loads the persona for the specified `sectionId`.
- Checks environment variables to determine the active strategy.
- **Routing Priority:**
  1. **Remote MCP Agent:** If `REMOTE_AGENT_ENDPOINT` is defined. The orchestrator forwards the prompt, persona, and available tools to the external agent pipeline.
  2. **Managed Local Agent:** If `NVIDIA_API_KEY` (or Gemini, etc.) is defined. The orchestrator builds the prompt and uses the local SDK or fetch.
  3. **Prerecorded Fallback:** If cost limits are hit, or no AI API keys are configured, routes to the local QA JSON files.

### 3. Agent Protocol

When speaking to a Remote Agent over HTTPS/SSE, the payload conforms strictly to the following structure to ensure compatibility:

#### Request (Portfolio -> Remote Agent)

```json
{
  "sectionId": "experience",
  "prompt": "What roles used Kubernetes?",
  "persona": {
    "name": "Experience Agent",
    "scope": ["work-history", "roles"],
    "systemPrompt": "You are the Experience section agent..."
  },
  "contextTags": ["v1", "portfolio"],
  "stream": false
}
```

#### Response (Remote Agent -> Portfolio)

```json
{
  "text": "I managed 50+ microservices on Kubernetes at CloudScale.",
  "usedTools": ["get_experience"],
  "latencyMs": 840,
  "costTokens": 150
}
```

## Environment Configuration

The following environment variables drive the orchestrator:

| Variable | Description |
|----------|-------------|
| `NVIDIA_API_KEY` | Primary managed LLM provider (NVIDIA). |
| `GEMINI_API_KEY` | (Optional) Fallback/Alternative LLM provider. |
| `REMOTE_AGENT_ENDPOINT` | (Optional) URL for a remote custom agent (e.g., `https://my-langgraph-agent.example.com/ask`). If set, overrides direct API key usage. |
| `REMOTE_AGENT_TOKEN` | (Optional) Bearer token for the remote agent endpoint. |
| `AI_BUDGET_DAILY` | Default `5.00`. Max USD spend per day. |
| `FORCE_DEMO_MODE` | If `true`, forces all queries to hit prerecorded fallback JSONs regardless of keys. |

## Tool Injection & Context (RAG)

Agents (whether local or remote) do not hold the raw data themselves.

- Local managed agents use the MCP SDK / Function Calling to execute tools like `get_experience`.
- Remote agents must pull the same data via the exposed `ui-server` MCP protocol or Graph-RAG endpoint. The portfolio passes the permitted `sectionId` tools in the request context.

## Telemetry & Audit

Every orchestration event logs:

- `timestamp`
- `sectionId`
- `routingPath` (`REMOTE`, `LOCAL_GEMINI`, `FALLBACK`)
- `latencyMs`
- `costEstimate`
- `status` (`success`, `timeout`, `error`)

This ensures the developer can monitor agent performance and safely tune the budget constraints.

## Related

- [[MCP Server]]
- [[RAG]]
- [[LangGraph]]
