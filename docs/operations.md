# Operations Guide

Operational procedures for running and maintaining CareerGraph Wiki MCP UI.

## Overview

This guide covers backup, restore, reindexing, linting, and troubleshooting procedures for daily operations.

## Quick Commands

```bash
# View all available commands
make help

# Start all services
make start

# Stop all services
make stop

# View service logs
make logs

# Live log watching
make logs-live
```

---

## Backup Procedures

### Wiki Markdown Files

The wiki content is stored as Markdown files in the `wiki/` directory.

**Manual Backup:**

```bash
# Create timestamped backup
timestamp=$(date +%Y%m%d_%H%M%S)
tar -czf "wiki_backup_${timestamp}.tar.gz" wiki/

# Or using rsync for incremental backup
rsync -av --delete wiki/ /path/to/backup/wiki/
```

**Backup Locations:**

| Path | Description |
|------|-------------|
| `wiki/` | All wiki Markdown files |
| `wiki/career/` | Career-related pages |
| `wiki/projects/` | Project pages |
| `wiki/skills/` | Skills pages |
| `wiki/profile/` | Profile pages |

### Configuration Backup

**Critical Files to Backup:**

```bash
# Create config backup
tar -czf config_backup_$(date +%Y%m%d).tar.gz \
  .env \
  .env.example \
  apps/api/.env 2>/dev/null
```

**Note:** Never commit `.env` files to version control. The `.env.example` template is safe to store.

### Database Backups (If Using SQLite)

If your deployment uses SQLite for any data store:

```bash
# Find SQLite databases
find . -name "*.db" -o -name "*.sqlite" 2>/dev/null

# Backup each database
sqlite3 data.db ".backup 'data.db.backup'"
```

---

## Restore Procedures

### Restore Wiki from Backup

```bash
# Stop services first
make stop

# Extract backup
tar -xzf wiki_backup_YYYYMMDD_HHMMSS.tar.gz

# Verify files restored
ls -la wiki/

# Restart services
make start
```

**Expected Outcome:** Wiki pages appear in the web UI immediately after restart.

### Restore Configuration

```bash
# Restore from backup
tar -xzf config_backup_YYYYMMDD.tar.gz

# Verify .env exists and has required keys
grep -E "^(NVIDIA_API_KEY|GITHUB_TOKEN)=" .env

# Restart API to pick up new config
make restart
```

---

## Reindexing Operations

Reindexing rebuilds the knowledge graph and search index from wiki content.

### When to Reindex

- After bulk wiki imports
- When graph data appears stale
- After migrating to a new server
- When links between pages are broken

### Run Reindex

```bash
# Via API endpoint
curl -X POST http://localhost:8000/wiki/reindex

# Response format:
# {"success": true, "pages_indexed": 42}
```

### Manual Graph Rebuild

The graph is built from wikilinks (`[[page-name]]`) and frontmatter metadata. To trigger a manual rebuild:

1. **Via API:**
   ```bash
   curl -X POST http://localhost:8000/wiki/reindex
   ```

2. **Via Makefile:** (if target exists)
   ```bash
   make reindex
   ```

### Verify Reindex Success

```bash
# Check graph endpoint returns data
curl http://localhost:8000/wiki/graph | jq '.nodes | length'

# Should return count > 0 if wiki has content
```

---

## Linting and Validation

### Run All Linters

```bash
# Run linting
make lint

# Output includes:
# - Python (Ruff)
# - TypeScript (ESLint)
```

### Individual Linters

```bash
# Python linting
cd apps/api && ruff check .

# TypeScript linting
cd apps/web && pnpm lint

# Type checking
make typecheck
```

### Wiki Content Validation

```bash
# Lint wiki pages via API
curl -X POST http://localhost:8000/wiki/lint

# Response format:
# {"issues": [{"file": "wiki/projects/example.md", "line": 10, "message": "..."}]}
```

### Common Lint Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| Missing frontmatter | Page lacks required fields | Add `title` and `type` to frontmatter |
| Invalid wikilink | Link target does not exist | Create target page or fix link |
| Trailing whitespace | Lines end with spaces | Use `make lint` auto-fix |

### Auto-fix Lint Issues

```bash
# Python auto-fix
cd apps/api && ruff check --fix .

# Then commit the fixes
git add -A && git commit -m "fix: resolve lint issues"
```

---

## Source Sync Troubleshooting

### GitHub Sync

**Run Sync:**
```bash
make sync
```

**Expected Output:**
```
📡 Syncing from GitHub...
🔍 Checking configuration...
   GITHUB_OWNER: ✅ SET
   GITHUB_TOKEN: ✅ SET
   WIKI_ROOT: ./wiki

🚀 Syncing GitHub owner: your-username
📁 Initializing wiki structure...
📡 Fetching GitHub metadata...
✅ Created profile page: wiki/profile/github.md
✅ Created repo page: wiki/projects/repo-name.md
🎉 Sync complete! Created N wiki pages.
```

### Sync Troubleshooting

#### Issue: "GITHUB_TOKEN not set"

**Cause:** Environment variable not configured.

**Fix:**
```bash
# Edit .env file
nano .env

# Add your token:
GITHUB_TOKEN=ghp_your_token_here

# Verify it loaded
grep GITHUB_TOKEN .env
```

#### Issue: "Failed to fetch from GitHub"

**Cause:** Invalid or expired token, or network issue.

**Fix:**
1. Verify token is valid: https://github.com/settings/tokens
2. Check token has `read:user` and `repo` scopes
3. Test connectivity:
   ```bash
   curl -H "Authorization: token $GITHUB_TOKEN" \
     https://api.github.com/user
   ```

#### Issue: Sync creates pages but graph is empty

**Cause:** Reindex not run after sync.

**Fix:**
```bash
curl -X POST http://localhost:8000/wiki/reindex
```

### Source Sync Common Issues

| Symptom | Cause | Solution |
|---------|-------|----------|
| Sync completes but no pages created | Wrong GITHUB_OWNER | Verify owner in `.env` |
| Rate limit errors | Too many API requests | Wait and retry, or usefine-grained token |
| Empty repositories synced | Repository has no description | Normal, pages still created |
| Pages missing topics/tags | GitHub API returns null | Add tags manually in frontmatter |

---

## Health Checks

### Service Health

```bash
# API health
curl http://localhost:8000/health
# Expected: {"status": "healthy", "version": "0.1.0"}

# Check logs for errors
make logs
```

### Verify All Services Running

```bash
# Check processes
ps aux | grep -E "(uvicorn|pnpm)" | grep -v grep

# Check ports
lsof -i :8000  # API
lsof -i :3000  # Web
```

---

## Log Locations

| Service | Log File | View Command |
|---------|----------|--------------|
| API | `/tmp/api.log` | `tail -f /tmp/api.log` |
| Web | `/tmp/web.log` | `tail -f /tmp/web.log` |

```bash
# View recent logs
make logs

# Follow logs in real-time
make logs-live
```

---

## Maintenance

### Clean Build Artifacts

```bash
make clean
```

This removes:
- `apps/web/.next/`
- `apps/web/node_modules/` (if specified)
- Python `__pycache__` directories
- `.ruff_cache/` and `.pytest_cache/`

### Full Reset (Caution)

```bash
# Stop services
make stop

# Remove wiki content (CAREFUL - this deletes data)
# rm -rf wiki/*

# Remove all caches
make clean

# Restart
make start
```

---

## Environment Variables Reference

| Variable | Required | Description |
|----------|----------|-------------|
| `NVIDIA_API_KEY` | Yes | For LLM-based features |
| `GITHUB_TOKEN` | No | For GitHub sync |
| `VERCEL_TOKEN` | No | For Vercel integration |
| `CLOUDFLARE_API_TOKEN` | No | For Cloudflare sync |
| `WIKI_ROOT` | No | Wiki directory path (default: `./wiki`) |
| `NEXT_PUBLIC_API_URL` | Yes | API endpoint for web UI |

---

## Emergency Procedures

### Service Won't Start

```bash
# Check if ports are in use
lsof -i :8000
lsof -i :3000

# Kill stuck processes
pkill -f "uvicorn"
pkill -f "pnpm"

# Restart
make start
```

### API Returns 500 Errors

```bash
# Check API logs
tail -100 /tmp/api.log

# Common causes:
# - Missing environment variables
# - Database connection issues
# - Import errors in Python code
```

### Web UI Shows Blank Page

```bash
# Check web logs
tail -100 /tmp/web.log

# Try rebuilding
cd apps/web && pnpm build

# Clear browser cache
```

---

## Getting Help

1. **Check logs first** - most issues are logged with details
2. **Review this guide** - common issues are documented above
3. **Consult README.md** - setup and configuration details
4. **Check deployment.md** - for deployment-specific issues