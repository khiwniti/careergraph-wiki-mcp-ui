"""
Vercel Sync Service

Fetches project and deployment data from Vercel API and syncs to wiki.
"""
import os
import requests
from typing import List, Dict
from datetime import datetime


class VercelSync:
    """Sync projects from Vercel to wiki."""

    def __init__(self, token: str, team_id: str):
        self.token = token
        self.team_id = team_id
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        })

    def get_projects(self) -> List[Dict]:
        """Fetch all projects for the team."""
        projects = []

        # Get team projects
        response = self.session.get(
            'https://api.vercel.com/v9/projects',
            params={'teamId': self.team_id}
        )

        if response.status_code != 200:
            print(f"Vercel API error: {response.status_code} - {response.text}")
            return projects

        data = response.json()
        projects = data.get('projects', [])

        return projects

    def get_deployments(self, project_id: str) -> List[Dict]:
        """Fetch deployments for a project."""
        response = self.session.get(
            'https://api.vercel.com/v6/deployments',
            params={'projectId': project_id, 'teamId': self.team_id}
        )

        if response.status_code != 200:
            return []

        data = response.json()
        return data.get('deployments', [])

    def sync_all(self, wiki_root: str) -> Dict:
        """
        Sync all Vercel projects to wiki.
        Returns sync result with stats.
        """
        projects = self.get_projects()

        if not projects:
            return {'success': False, 'error': 'No projects found', 'projects_synced': 0}

        synced = 0
        for project in projects:
            try:
                self._sync_project_to_wiki(project, wiki_root)
                synced += 1
            except Exception as e:
                print(f"Error syncing {project.get('name', 'unknown')}: {e}")

        return {
            'success': True,
            'projects_synced': synced,
            'total': len(projects)
        }

    def _sync_project_to_wiki(self, project: Dict, wiki_root: str) -> None:
        """Sync a single Vercel project to wiki."""
        project_name = project['name']
        slug = f"vercel/{project_name}"
        file_path = f"{wiki_root}/{slug}.md"

        # Get project metadata
        framework = project.get('framework', 'Unknown')
        git_repo = project.get('gitRepository', {}) or {}
        repo_name = git_repo.get('name', '')

        # Build tags
        tags = ['vercel', 'deployed']
        if framework:
            tags.append(framework.lower().replace('-', ' ').replace(' ', '-'))

        # Build content
        content = f"""---
title: {project_name}
type: vercel_project
tags: {tags}
provider: vercel
status: {'production' if project.get('productionBranch') else 'development'}
synced_at: {datetime.utcnow().isoformat()}
---

# {project_name}

Vercel project deployed on Vercel platform.

## Project Info

| Property | Value |
|----------|-------|
| Framework | {framework} |
| Production Branch | {project.get('productionBranch', 'main')} |
| Repository | {repo_name} |
| Created | {self._format_date(project.get('createdAt'))} |
| Updated | {self._format_date(project.get('updatedAt'))} |

## Links

{self._build_links(project)}

## Environment

- **Production URL**: {self._get_production_url(project)}
- **Framework**: {framework}
"""

        # Write file
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w') as f:
            f.write(content)

    def _format_date(self, timestamp) -> str:
        """Format Unix timestamp to readable date."""
        if not timestamp:
            return 'N/A'
        try:
            return datetime.fromtimestamp(timestamp / 1000).strftime('%Y-%m-%d')
        except:
            return 'N/A'

    def _get_production_url(self, project: Dict) -> str:
        """Get production URL for project."""
        aliases = project.get('aliases', [])
        if aliases:
            return f"https://{aliases[0]}"

        # Fallback to project name
        return f"https://{project.get('name')}.vercel.app"

    def _build_links(self, project: Dict) -> str:
        """Build markdown links section."""
        links = []

        # Vercel dashboard link
        links.append(f"- [Vercel Dashboard](https://vercel.com/{self.team_id}/{project['name']})")

        # Production URL
        prod_url = self._get_production_url(project)
        links.append(f"- [Production URL]({prod_url})")

        return '\n'.join(links)


def sync_vercel_projects(wiki_root: str) -> Dict:
    """
    Main sync function.
    Fetches Vercel token and team ID from environment.
    """
    token = os.getenv('VERCEL_TOKEN')
    team_id = os.getenv('VERCEL_TEAM_ID')

    if not token or not team_id:
        return {
            'success': False,
            'error': 'Vercel credentials not configured. Set VERCEL_TOKEN and VERCEL_TEAM_ID in .env'
        }

    syncer = VercelSync(token, team_id)
    return syncer.sync_all(wiki_root)
