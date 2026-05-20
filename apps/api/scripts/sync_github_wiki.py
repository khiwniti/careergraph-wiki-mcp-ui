#!/usr/bin/env python3
"""
Initialize Wiki from GitHub

Syncs your GitHub repositories and profile to create initial wiki pages.
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
root_dir = Path(__file__).parent.parent.parent.parent
env_path = root_dir / '.env'
load_dotenv(env_path)

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.connectors.github import GitHubConnector
from app.wiki.initializer import initialize_wiki
from app.wiki.navigation import log_change
import asyncio


async def sync_github_to_wiki():
    """
    Sync GitHub profile and repos to wiki.
    
    Creates:
    - Profile page with bio, stats
    - Page per repository
    - Skill pages from languages/topics
    """
    wiki_root = os.getenv('WIKI_ROOT', './wiki')
    github_owner = os.getenv('GITHUB_OWNER')
    github_token = os.getenv('GITHUB_TOKEN')
    
    print(f"🔍 Checking configuration...")
    print(f"   GITHUB_OWNER: {github_owner or '❌ NOT SET'}")
    print(f"   GITHUB_TOKEN: {'✅ SET' if github_token else '❌ NOT SET'}")
    print(f"   WIKI_ROOT: {wiki_root}")
    print()
    
    if not github_owner:
        print("❌ GITHUB_OWNER not set in .env file")
        print(f"   Please edit {env_path} and add:")
        print(f"   GITHUB_OWNER=khiwniti")
        return
    
    if not github_token:
        print("❌ GITHUB_TOKEN not set in .env file")
        print(f"   Please edit {env_path} and add your token:")
        print(f"   GITHUB_TOKEN=ghp_xxxxx")
        print(f"   Get a token from: https://github.com/settings/tokens")
        return
    
    print(f"🚀 Syncing GitHub owner: {github_owner}")
    
    # Initialize wiki structure
    print("📁 Initializing wiki structure...")
    initialize_wiki(wiki_root)
    
    # Create connector
    connector = GitHubConnector(github_token)
    
    # Fetch metadata
    print("📡 Fetching GitHub metadata...")
    try:
        metadata = await connector.fetch_metadata()
    except Exception as e:
        print(f"❌ Failed to fetch from GitHub: {e}")
        print(f"   Make sure your GITHUB_TOKEN is valid")
        return
    
    # Create profile page
    profile = metadata.get('profile', {})
    if profile:
        profile_path = f"{wiki_root}/profile/github.md"
        with open(profile_path, 'w') as f:
            f.write(f"""---
title: GitHub Profile
type: profile
provider: github
tags: [profile, social]
---

# GitHub Profile

**Username:** {profile.get('login', 'Unknown')}
**Name:** {profile.get('name', 'Unknown')}
**Bio:** {profile.get('bio', 'No bio')}

## Stats
- **Public Repos:** {profile.get('public_repos', 0)}
- **Followers:** {profile.get('followers', 0)}
- **Following:** {profile.get('following', 0)}

## Links
- **Profile:** {profile.get('html_url', '')}
- **Company:** {profile.get('company', 'Not specified')}
- **Location:** {profile.get('location', 'Not specified')}

---
*Auto-generated from GitHub*
""")
        print(f"✅ Created profile page: {profile_path}")
        log_change(wiki_root, 'CREATE', 'profile/github')
    
    # Create repo pages
    repos = metadata.get('repos', [])
    for repo in repos:
        repo_name = repo.get('name', 'unknown')
        repo_path = f"{wiki_root}/projects/{repo_name}.md"
        
        with open(repo_path, 'w') as f:
            f.write(f"""---
title: {repo.get('name', 'Unknown')}
type: project
provider: github
tags: {repo.get('topics', [])}
languages: {repo.get('language', 'Unknown')}
---

# {repo.get('name', 'Unknown')}

{repo.get('description', 'No description')}

## Details
- **Stars:** {repo.get('stargazers_count', 0)}
- **Forks:** {repo.get('forks_count', 0)}
- **Language:** {repo.get('language', 'Unknown')}
- **Default Branch:** {repo.get('default_branch', 'main')}
- **Private:** {repo.get('private', False)}
- **Archived:** {repo.get('archived', False)}

## Links
- **URL:** {repo.get('html_url', '')}
- **Clone:** {repo.get('clone_url', '')}

---
*Auto-generated from GitHub*
""")
        print(f"✅ Created repo page: {repo_path}")
        log_change(wiki_root, 'CREATE', f'projects/{repo_name}')
    
    print(f"\n🎉 Sync complete! Created {len(repos) + 1} wiki pages.")
    print(f"📊 Wiki location: {wiki_root}")
    print("\nNext steps:")
    print("1. Run: cd apps/api && uvicorn app.main:app --reload")
    print("2. Run: cd apps/web && pnpm dev")
    print("3. Visit: http://localhost:3000/graph to see your knowledge graph!")


if __name__ == '__main__':
    asyncio.run(sync_github_to_wiki())
