"""
GitHub Sync Service

Fetches repository data from GitHub API and syncs to wiki.
"""
import os
import requests
from typing import List, Dict, Optional
from datetime import datetime


class GitHubSync:
    """Sync repositories from GitHub to wiki."""

    def __init__(self, token: str, owner: str):
        self.token = token
        self.owner = owner
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'token {token}',
            'Accept': 'application/vnd.github.v3+json'
        })

    def get_user_repos(self, per_page: int = 100) -> List[Dict]:
        """Fetch all repositories for the owner."""
        repos = []
        page = 1

        while True:
            response = self.session.get(
                f'https://api.github.com/users/{self.owner}/repos',
                params={'per_page': per_page, 'page': page, 'sort': 'updated', 'direction': 'desc'}
            )

            if response.status_code != 200:
                print(f"GitHub API error: {response.status_code} - {response.text}")
                break

            page_repos = response.json()
            if not page_repos:
                break

            repos.extend(page_repos)

            # If we got less than per_page, we're on the last page
            if len(page_repos) < per_page:
                break

            page += 1

        return repos

    def get_repo_languages(self, repo_path: str) -> List[str]:
        """Fetch languages for a specific repository."""
        response = self.session.get(
            f'https://api.github.com/repos/{repo_path}/languages'
        )

        if response.status_code != 200:
            return []

        # Returns dict like {"Python": 12345, "JavaScript": 6789}
        lang_data = response.json()

        # Get top languages by bytes
        sorted_langs = sorted(lang_data.items(), key=lambda x: x[1], reverse=True)
        return [lang for lang, _ in sorted_langs[:5]]

    def get_repo_topics(self, repo_path: str) -> List[str]:
        """Fetch topics for a specific repository."""
        response = self.session.get(
            f'https://api.github.com/repos/{repo_path}/topics',
            headers={'Accept': 'application/vnd.github.mercy-preview+json'}
        )

        if response.status_code != 200:
            return []

        data = response.json()
        return data.get('names', [])

    def get_org_repos(self, org: str, per_page: int = 100) -> List[Dict]:
        """Fetch all repositories for an organization."""
        repos = []
        page = 1

        while True:
            response = self.session.get(
                f'https://api.github.com/orgs/{org}/repos',
                params={'per_page': per_page, 'page': page, 'sort': 'updated', 'direction': 'desc'}
            )

            if response.status_code != 200:
                print(f"GitHub Org API error: {response.status_code} - {response.text}")
                break

            page_repos = response.json()
            if not page_repos:
                break

            repos.extend(page_repos)

            if len(page_repos) < per_page:
                break

            page += 1

        return repos

    def sync_all(self, wiki_root: str, include_orgs: bool = True) -> Dict:
        """
        Sync all repositories to wiki.
        Returns sync result with stats.
        """
        repos = self.get_user_repos()
        stats = {'user_repos': len(repos), 'org_repos': 0}

        # Also sync organization repositories
        if include_orgs:
            orgs = self.get_user_orgs()
            for org in orgs:
                org_repos = self.get_org_repos(org)
                stats['org_repos'] += len(org_repos)
                # Add org prefix to repos
                for repo in org_repos:
                    repo['_org'] = org
                repos.extend(org_repos)

        if not repos:
            return {'success': False, 'error': 'No repositories found', 'repos_synced': 0}

        synced = 0
        skipped = 0

        for repo in repos:
            # Skip forks by default (can be configured)
            if repo.get('fork', False):
                skipped += 1
                continue

            try:
                self._sync_repo_to_wiki(repo, wiki_root)
                synced += 1
            except Exception as e:
                print(f"Error syncing {repo.get('name', 'unknown')}: {e}")
                skipped += 1

        return {
            'success': True,
            'repos_synced': synced,
            'repos_skipped': skipped,
            'total': len(repos),
            'user_repos': stats['user_repos'],
            'org_repos': stats['org_repos']
        }

    def get_user_orgs(self) -> List[str]:
        """Get list of organizations the user belongs to."""
        response = self.session.get('https://api.github.com/user/orgs')
        if response.status_code != 200:
            return []

        data = response.json()
        return [org['login'] for org in data]

    def _sync_repo_to_wiki(self, repo: Dict, wiki_root: str) -> None:
        """Sync a single repository to wiki."""
        repo_name = repo['name']
        org = repo.get('_org')
        full_name = repo.get('full_name', repo_name)  # e.g., "owner/repo"

        # Prefix with org name if from organization
        if org:
            slug = f"repos/{org}/{repo_name}"
        else:
            slug = f"repos/{repo_name}"

        file_path = f"{wiki_root}/{slug}.md"

        # Get additional data using full_name (owner/repo path)
        languages = self.get_repo_languages(full_name)
        topics = self.get_repo_topics(full_name)

        # Map GitHub topics to wiki tags
        tags = topics[:5]  # Limit to 5 topics
        if languages:
            tags.extend([lang.lower().replace('#', '') for lang in languages[:3]])

        # Build content
        description = repo.get('description', '') or 'No description provided.'
        homepage = repo.get('homepage', '')
        default_branch = repo.get('default_branch', 'main')

        content = f"""---
title: {repo_name}
type: repo
tags: {tags}
provider: github
status: {'archived' if repo.get('archived') else 'active'}
synced_at: {datetime.utcnow().isoformat()}
---

# {repo.get('full_name', repo_name)}

{description}

## Repository Info

| Property | Value |
|----------|-------|
| Stars | {repo.get('stargazers_count', 0)} |
| Forks | {repo.get('forks_count', 0)} |
| Watchers | {repo.get('watchers_count', 0)} |
| Issues | {repo.get('open_issues_count', 0)} |
| Default Branch | {default_branch} |
| Language | {repo.get('language', 'N/A')} |
| License | {repo.get('license', {}).get('name', 'N/A') if repo.get('license') else 'N/A'} |
| Created | {repo.get('created_at', '')[:10] if repo.get('created_at') else 'N/A'} |
| Updated | {repo.get('updated_at', '')[:10] if repo.get('updated_at') else 'N/A'} |

## Links

- [GitHub Repository]({repo.get('html_url', '')})
{f'- [Homepage]({homepage})' if homepage else ''}
## Topics

{' '.join([f'`{t}`' for t in topics]) if topics else 'No topics'}

## Languages

{', '.join(languages) if languages else 'No language data'}

## Description

{description}
"""

        # Write file
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w') as f:
            f.write(content)


def sync_github_repos(wiki_root: str) -> Dict:
    """
    Main sync function.
    Fetches GitHub token and owner from environment.
    """
    token = os.getenv('GITHUB_TOKEN')
    owner = os.getenv('GITHUB_OWNER')

    if not token or not owner:
        return {
            'success': False,
            'error': 'GitHub credentials not configured. Set GITHUB_TOKEN and GITHUB_OWNER in .env'
        }

    syncer = GitHubSync(token, owner)
    return syncer.sync_all(wiki_root)
