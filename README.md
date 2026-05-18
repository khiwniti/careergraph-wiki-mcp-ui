# CareerGraph Wiki MCP UI

A real-state-only MCP-native personal LLM Wiki UI for asking fluent career/project questions from verified GitHub, Vercel, Cloudflare, and curated markdown evidence.

## Current Status

This repository was initialized with GitHub Spec Kit using:

```bash
specify init careergraph-wiki-mcp-ui --integration codex --branch-numbering timestamp --ignore-agent-tools
```

The comprehensive feature specification, implementation plan, contracts, data model, quickstart, and tasks are in:

```text
specs/20260518-131530-careergraph-wiki-mcp-ui/
```

## Principle

No mock career dashboards. No fake graph nodes. No placeholder project cards. Every production UI surface must render real wiki/API/MCP state or a clearly marked empty state.
