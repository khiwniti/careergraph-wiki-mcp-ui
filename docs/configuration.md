# Configuration Guide

## Environment Variables

Copy `.env.example` to `.env` and configure the following variables:

### Required Variables

```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Wiki Configuration
WIKI_ROOT=./wiki

# Vector Store (optional, defaults to in-memory)
# QDRANT_URL=http://localhost:6333
# LANCEDB_PATH=./wiki/.lancedb
```

### Optional Variables

```bash
# GitHub Sync (for US4 Source Sync)
# GITHUB_TOKEN=ghp_xxx

# Vercel Sync
# VERCEL_TOKEN=xxx
# VERCEL_ORG_ID=xxx

# Cloudflare Sync
# CLOUDFLARE_API_TOKEN=xxx
# CLOUDFLARE_ACCOUNT_ID=xxx

# LLM Configuration (for ask-anything and career intelligence)
# OPENAI_API_KEY=sk-xxx
# ANTHROPIC_API_KEY=sk-ant-xxx
```

## Validation

The application validates environment variables on startup:

1. `WIKI_ROOT` must be a valid writable path
2. If `QDRANT_URL` is set, it must be reachable
3. API keys are validated when their respective connectors are first used

## Local Development

For local development without external services:

```bash
# Copy the example file
cp .env.example .env

# Run the API
cd apps/api
uvicorn app.main:app --reload

# Run the web UI
cd apps/web
npm run dev
```

## Production Deployment

See [deployment.md](./deployment.md) for production configuration.
