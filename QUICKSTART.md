# Quickstart Guide

## ⚠️ IMPORTANT: Security First

**Your API tokens were exposed in conversation. Please:**

1. **Revoke GitHub token**: https://github.com/settings/tokens
2. **Revoke Vercel token**: https://vercel.com/account/settings/tokens  
3. **Revoke Cloudflare token**: https://dash.cloudflare.com/profile/api-tokens

Then create NEW tokens and add them to your `.env` file (never commit tokens to git!).

---

## Step 1: Set Up Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your NEW tokens:
nano .env
# Or use your preferred editor
```

### Required Variables

```env
# GitHub (get from https://github.com/settings/tokens)
GITHUB_OWNER=khiwniti
GITHUB_TOKEN=ghp_your_new_token_here

# Vercel (get from https://vercel.com/account/settings/tokens)
VERCEL_TEAM_ID=team_BDajhVstMfzPkIvc86fm9lnp
VERCEL_TOKEN=vcp_your_new_token_here

# Cloudflare (get from https://dash.cloudflare.com/profile/api-tokens)
CLOUDFLARE_ACCOUNT_ID=5adf62efd6cf179a8939c211b155e229
CLOUDFLARE_API_TOKEN=cfat_your_new_token_here

# NVIDIA API (get from https://build.nvidia.com)
NVIDIA_API_KEY=nvapi-your-key-here
NVIDIA_MODEL=meta/llama-3.1-70b-instruct
```

---

## Step 2: Install Dependencies

```bash
# Install Node.js dependencies
pnpm install

# Install Python dependencies
cd apps/api
pip install -r requirements.txt
cd ../..
```

---

## Step 3: Sync Your GitHub to Wiki

This will create wiki pages from your GitHub profile and repositories:

```bash
cd apps/api
python scripts/sync_github_wiki.py
```

This creates:
- `wiki/profile/github.md` - Your GitHub profile
- `wiki/projects/<repo-name>.md` - One page per repository
- `wiki/index.md` - Auto-generated index
- `wiki/log.md` - Audit log

---

## Step 4: Run the Application

### Terminal 1: Backend API
```bash
cd apps/api
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 2: Frontend Web
```bash
cd apps/web
pnpm dev
```

---

## Step 5: Access the Application

Open your browser to:
- **Web UI**: http://localhost:3000
- **Wiki Explorer**: http://localhost:3000/wiki
- **Graph Viewer**: http://localhost:3000/graph
- **Ask Anything**: http://localhost:3000/ask
- **Sources**: http://localhost:3000/sources
- **Career**: http://localhost:3000/career

---

## Step 6: Test the Full Flow

### 1. View Your Wiki
- Navigate to `/wiki`
- You should see pages created from GitHub sync
- Click to edit and add more details

### 2. View Your Graph
- Navigate to `/graph`
- You should see nodes for your profile and projects
- Click nodes to see details
- Double-click to open wiki pages

### 3. Ask Questions
- Navigate to `/ask`
- Try: "What projects do I have?"
- Try: "What skills are in my wiki?"
- Answers should cite your wiki pages

### 4. Sync Sources
- Navigate to `/sources`
- Click "Sync" on GitHub
- Should detect changes from your GitHub

---

## Troubleshooting

### "NVIDIA_API_KEY not set"
- Add your NVIDIA API key to `.env`
- Get one from: https://build.nvidia.com

### "Module not found: langgraph"
```bash
cd apps/api
pip install langgraph langchain
```

### "Graph is empty"
- Make sure you ran `python scripts/sync_github_wiki.py`
- Check that `wiki/` directory has `.md` files
- Run "Reindex" from the wiki page

### "Cannot connect to API"
- Make API server is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env`

---

## Next Steps

1. **Add more wiki pages** - Create pages about your skills, career goals
2. **Link pages** - Use `[[wikilinks]]` to connect concepts
3. **Ask questions** - Get cited answers from your knowledge
4. **View graph** - See your knowledge visually
5. **Sync regularly** - Keep wiki updated with GitHub changes

---

## Getting NVIDIA API Key

1. Go to https://build.nvidia.com
2. Sign up / Sign in
3. Go to API Keys
4. Create new key
5. Copy to `.env` as `NVIDIA_API_KEY`

Supported models:
- `meta/llama-3.1-70b-instruct` (default)
- `meta/llama-3.1-405b-instruct`
- `mistralai/mistral-large`
- `google/gemma-7b`

---

## Support

- Check `docs/configuration.md` for detailed config
- Check `PROJECT_STATUS.md` for implementation status
- Review `docs/no-mock-data-policy.md` for data principles
