# Deployment Guide

Comprehensive deployment instructions for CareerGraph Wiki MCP UI, covering local development, Vercel frontend hosting, API backend deployment, and Cloudflare DNS configuration.

## Prerequisites

### Required Accounts

- **Vercel Account**: [vercel.com](https://vercel.com) - for frontend deployment
- **GitHub Account**: for source sync features
- **Cloudflare Account**: [cloudflare.com](https://cloudflare.com) - for DNS and potential backend deployment

### Software Requirements

| Software | Version | Purpose |
|----------|---------|---------|
| Node.js | 20+ | Frontend runtime |
| Python | 3.12+ | Backend runtime |
| pnpm | 9+ | Package manager |
| Git | Latest | Version control |

### API Keys Needed

| Service | Key Type | Purpose |
|---------|----------|---------|
| NVIDIA API | `NVIDIA_API_KEY` | LLM inference for ask-anything feature |
| GitHub | `GITHUB_TOKEN` | Source sync (optional) |
| Vercel | `VERCEL_TOKEN` | Vercel integration (optional) |
| Cloudflare | `CLOUDFLARE_API_TOKEN` | Cloudflare sync (optional) |

## Local Development

### Initial Setup

```bash
# Clone the repository
git clone <repository-url>
cd careergraph-wiki-mcp-ui

# Install dependencies
pnpm install

# Set up environment
cp .env.example .env
```

### Configure Environment

Edit `.env` with your API keys:

```bash
# Required for LLM features
NVIDIA_API_KEY=nvapi-your-key-here

# Optional: for source sync features
GITHUB_TOKEN=ghp_your_token
CLOUDFLARE_API_TOKEN=cfat_your_token
```

For full configuration details, see [Configuration Guide](./configuration.md).

### Start Services

**Option 1: Use Makefile (recommended)**

```bash
# Start all services at once
make start

# Or use the alias
make dev
```

Expected output:
```
🚀 Starting API server...
✅ API server started on http://localhost:8000
🎨 Starting Web UI...
✅ Web UI started on http://localhost:3000

╔══════════════════════════════════════════════════════════╗
║  ✅ All Services Started!                                ║
╠══════════════════════════════════════════════════════════╣
║  🌐 API:  http://localhost:8000                         ║
║  🎨 Web:  http://localhost:3000                         ║
║  📊 Graph: http://localhost:3000/graph                  ║
╚══════════════════════════════════════════════════════════╝
```

**Option 2: Manual Start**

```bash
# Terminal 1: Start API
cd apps/api
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Start Web UI
cd apps/web
pnpm dev
```

**Option 3: Use Turbo (monorepo)**

```bash
pnpm dev
```

### Verify Installation

```bash
# Check API health
curl http://localhost:8000/health

# Check frontend
open http://localhost:3000
```

## Vercel Frontend Deployment

### Connect to Vercel

**Option 1: Vercel CLI**

```bash
# Install Vercel CLI globally
npm install -g vercel

# Login to Vercel
vercel login

# Deploy from web app directory
cd apps/web
vercel

# Follow prompts:
# - Set up and deploy? Yes
# - Which scope? Select your team/organization
# - Link to existing project? No (create new)
# - Project name? careergraph-wiki-mcp-ui
# - Directory? ./
# - Override settings? No
```

**Option 2: Vercel Dashboard**

1. Go to [vercel.com](https://vercel.com)
2. Click "Add New" > "Project"
3. Import your GitHub repository
4. Configure project:
   - **Framework Preset**: Next.js
   - **Root Directory**: `./apps/web`
   - **Build Command**: `pnpm build` (or `npm run build`)
   - **Output Directory**: `.next`
5. Click "Deploy"

### Configure Environment Variables

In Vercel dashboard (Project > Settings > Environment Variables):

| Name | Value | Environments |
|------|-------|--------------|
| `NVIDIA_API_KEY` | `nvapi-xxx` | Production, Preview, Development |
| `NEXT_PUBLIC_API_URL` | `https://your-api-domain.com` | Production |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Development |
| `WIKI_ROOT` | `/data/wiki` | All |

### Deploy with CI/CD

Add to `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Vercel

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Setup pnpm
        uses: pnpm/action-setup@v2
        with:
          version: 9

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'pnpm'

      - name: Install dependencies
        run: pnpm install

      - name: Install Vercel CLI
        run: pnpm add -g vercel

      - name: Pull Vercel Environment
        run: vercel pull --yes --environment=production --token=${{ secrets.VERCEL_TOKEN }}

      - name: Build Project
        run: vercel build --prod --token=${{ secrets.VERCEL_TOKEN }}

      - name: Deploy to Vercel
        run: vercel deploy --prebuilt --prod --token=${{ secrets.VERCEL_TOKEN }}
```

Add `VERCEL_TOKEN` to GitHub secrets (Repository > Settings > Secrets).

### Custom Domain (optional)

1. In Vercel dashboard, go to Project > Settings > Domains
2. Add your domain (e.g., `wiki.yourdomain.com`)
3. Update nameservers as instructed (see Cloudflare DNS section below)
4. Wait for SSL certificate provisioning

## API Backend Deployment

The FastAPI backend can be deployed to multiple platforms. Choose based on your needs.

### Option 1: Vercel Serverless Functions

Create `apps/api/vercel.json`:

```json
{
  "version": 2,
  "builds": [
    {
      "src": "main.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "main.py"
    }
  ]
}
```

Update `apps/api/main.py` for serverless:

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Configure CORS for Vercel
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ... your routes

# Vercel serverless handler
handler = app
```

Deploy:

```bash
cd apps/api
vercel --prod
```

### Option 2: Cloudflare Workers

Create `apps/api/wrangler.toml`:

```toml
name = "careergraph-api"
main = "main.py"
compatibility_date = "2024-01-01"

[site]
bucket = "./assets"

[env.production]
name = "careergraph-api"
vars = { ENVIRONMENT = "production" }
```

Convert FastAPI to Workers-compatible ASGI using `pyodide` or deploy as a separate service.

### Option 3: Traditional Server (Railway, Render, Fly.io)

**Railway Example:**

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Initialize
cd apps/api
railway init

# Deploy
railway up
```

**Environment variables on Railway:**
- `NVIDIA_API_KEY`
- `WIKI_ROOT=/app/wiki`
- `PORT=8000`

### Option 4: Docker Container

Create `Dockerfile` in `apps/api/`:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY pyproject.toml .
RUN pip install .

# Copy application
COPY . .

# Run
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:

```bash
docker build -t careergraph-api apps/api/
docker run -p 8000:8000 \
  -e NVIDIA_API_KEY=your-key \
  -v $(pwd)/wiki:/app/wiki \
  careergraph-api
```

## Cloudflare DNS Configuration

### Set Up Cloudflare for Your Domain

1. Log in to [Cloudflare Dashboard](https://dash.cloudflare.com)
2. Select your domain (or add a new one)
3. Go to **DNS** > **Records**

### Add DNS Records

| Type | Name | Content | Proxy Status |
|------|------|---------|--------------|
| A | api | `<your-server-ip>` | Proxied |
| CNAME | wiki | `<vercel-project>.vercel.app` | Proxied |
| CNAME | www | `@` | Proxied |

**Example for custom subdomain:**

```
# API backend
Type: A
Name: api
Content: 192.0.2.1 (your server IP)
Proxy: Yes (or No for raw performance)

# Frontend
Type: CNAME
Name: wiki
Content: careergraph-wiki-mcp-ui.vercel.app
Proxy: Yes
```

### Update .env for Production

```bash
# Frontend .env
NEXT_PUBLIC_API_URL=https://api.yourdomain.com

# Backend .env (if self-hosted)
API_HOST=0.0.0.0
API_PORT=8000
```

### SSL/TLS Settings

In Cloudflare dashboard, go to **SSL/TLS**:

- **Mode**: Full (recommended)
- **Always Use HTTPS**: On
- **Minimum TLS Version**: 1.2

### Page Rules (optional)

For redirecting non-www to www or vice versa:

```
URL: wiki.yourdomain.com/*
Setting: Forwarding URL - 301 Permanent Redirect
Destination: https://www.yourdomain.com/$1
```

## Production Checklist

Before going live:

- [ ] All environment variables configured
- [ ] API health endpoint responding: `https://api.yourdomain.com/health`
- [ ] Frontend loads without errors
- [ ] LLM features working (ask-anything)
- [ ] Wiki sync functional (if using)
- [ ] SSL certificate active (green lock in browser)
- [ ] DNS propagating: `dig yourdomain.com`

## Troubleshooting

### Common Issues

**API returns 502 Bad Gateway**

```
Cause: API server not running or wrong port
Fix:
  - Check API is running: curl http://localhost:8000/health
  - Verify NEXT_PUBLIC_API_URL points to correct endpoint
  - Check Vercel logs: vercel logs
```

**CORS errors in browser console**

```
Cause: CORS not configured for production domain
Fix:
  - Update CORS middleware in FastAPI to include your domain
  - Example:
    allow_origins=["https://wiki.yourdomain.com"]
```

**Build fails on Vercel**

```
Cause: Missing dependencies or build command incorrect
Fix:
  - Verify build command: cd apps/web && pnpm build
  - Check environment variables are set in Vercel
  - Review build logs in Vercel dashboard
```

**Environment variables not loading**

```
Cause: Variable name mismatch or scope issue
Fix:
  - Check exact variable names in Vercel dashboard
  - Redeploy after changing variables (required on Vercel)
  - For client-side vars, ensure NEXT_PUBLIC_ prefix
```

**DNS changes not taking effect**

```
Cause: DNS propagation delay
Fix:
  - Wait up to 24-48 hours (usually faster)
  - Check with: dig +short yourdomain.com
  - Flush local DNS cache: sudo dscacheutil -flushcache
```

**Module not found: mcp**

```
Cause: MCP package not installed in production
Fix:
  cd apps/api && pip install mcp>=1.0.0
```

### Health Check Commands

```bash
# Local API health
curl http://localhost:8000/health

# Production API health
curl https://api.yourdomain.com/health

# Check DNS propagation
dig careergraph-wiki-mcp-ui.vercel.app

# Test CORS headers
curl -I -X OPTIONS \
  -H "Origin: https://wiki.yourdomain.com" \
  https://api.yourdomain.com/ask
```

### Useful Links

- [Vercel Documentation](https://vercel.com/docs)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [Cloudflare DNS Guide](https://developers.cloudflare.com/dns/)
- [Turbo Build Cache](https://turbo.build/repo/docs/core-concepts/caching)