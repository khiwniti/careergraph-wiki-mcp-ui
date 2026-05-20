"""
Cloudflare Sync Service

Fetches zones, DNS records, and Workers from Cloudflare API and syncs to wiki.
"""
import os
import requests
from typing import List, Dict
from datetime import datetime


class CloudflareSync:
    """Sync zones and resources from Cloudflare to wiki."""

    def __init__(self, api_token: str, account_id: str):
        self.api_token = api_token
        self.account_id = account_id
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {api_token}',
            'Content-Type': 'application/json'
        })

    def get_zones(self) -> List[Dict]:
        """Fetch all zones for the account."""
        # Note: Zones are accessed via /zones endpoint, not /accounts/{id}/zones
        response = self.session.get(
            'https://api.cloudflare.com/client/v4/zones',
            params={'account.id': self.account_id}
        )

        if response.status_code != 200:
            print(f"Cloudflare API error: {response.status_code} - {response.text}")
            return []

        data = response.json()
        return data.get('result', [])

    def get_workers(self) -> List[Dict]:
        """Fetch all Workers scripts."""
        response = self.session.get(
            f'https://api.cloudflare.com/client/v4/accounts/{self.account_id}/workers/scripts'
        )

        if response.status_code != 200:
            print(f"Cloudflare Workers API error: {response.status_code} - {response.text}")
            return []

        data = response.json()
        return data.get('result', [])

    def sync_all(self, wiki_root: str) -> Dict:
        """
        Sync all Cloudflare resources to wiki.
        Returns sync result with stats.
        """
        zones = self.get_zones()
        workers = self.get_workers()

        stats = {
            'success': True,
            'zones_synced': 0,
            'workers_synced': 0,
            'total_zones': len(zones),
            'total_workers': len(workers)
        }

        # Sync zones
        for zone in zones:
            try:
                self._sync_zone_to_wiki(zone, wiki_root)
                stats['zones_synced'] += 1
            except Exception as e:
                print(f"Error syncing zone {zone.get('name', 'unknown')}: {e}")

        # Sync workers
        for worker in workers:
            try:
                self._sync_worker_to_wiki(worker, wiki_root)
                stats['workers_synced'] += 1
            except Exception as e:
                print(f"Error syncing worker {worker.get('id', 'unknown')}: {e}")

        return stats

    def _sync_zone_to_wiki(self, zone: Dict, wiki_root: str) -> None:
        """Sync a single zone to wiki."""
        zone_name = zone['name'].replace('.', '-').replace(' ', '-')
        slug = f"cloudflare/zones/{zone_name}"
        file_path = f"{wiki_root}/{slug}.md"

        # Build tags
        status = zone.get('status', 'unknown')
        tags = ['cloudflare', 'dns', status]

        content = f"""---
title: {zone.get('name', 'Unknown Zone')}
type: cloudflare_zone
tags: {tags}
provider: cloudflare
status: {status}
synced_at: {datetime.utcnow().isoformat()}
---

# {zone.get('name', 'Unknown Zone')}

Cloudflare zone for DNS and security management.

## Zone Info

| Property | Value |
|----------|-------|
| Zone ID | {zone.get('id', 'N/A')} |
| Status | {status} |
| Type | {zone.get('type', 'full')} |
| Name Servers | {', '.join(zone.get('name_servers', []))} |
| Created | {zone.get('created_on', 'N/A')} |
| Modified | {zone.get('modified_on', 'N/A')} |

## DNS Records

This zone manages DNS records for the domain.

## Links

- [Cloudflare Dashboard](https://dash.cloudflare.com/{self.account_id})
"""

        # Write file
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w') as f:
            f.write(content)

    def _sync_worker_to_wiki(self, worker: Dict, wiki_root: str) -> None:
        """Sync a single Worker to wiki."""
        worker_name = worker.get('id', 'unknown-worker')
        slug = f"cloudflare/workers/{worker_name}"
        file_path = f"{wiki_root}/{slug}.md"

        # Build tags
        tags = ['cloudflare', 'worker', 'edge']
        if worker.get('usage_model'):
            tags.append(worker['usage_model'])

        content = f"""---
title: {worker_name}
type: cloudflare_worker
tags: {tags}
provider: cloudflare
status: active
synced_at: {datetime.utcnow().isoformat()}
---

# {worker_name}

Cloudflare Worker deployed on the edge.

## Worker Info

| Property | Value |
|----------|-------|
| Worker ID | {worker_name} |
| Usage Model | {worker.get('usage_model', 'bundled')} |
| Modified | {worker.get('modified_on', 'N/A')} |
| Created | {worker.get('created_on', 'N/A')} |

## Links

- [Cloudflare Dashboard](https://dash.cloudflare.com/{self.account_id}/workers)
"""

        # Write file
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w') as f:
            f.write(content)


def sync_cloudflare_resources(wiki_root: str) -> Dict:
    """
    Main sync function.
    Fetches Cloudflare credentials from environment.
    """
    api_token = os.getenv('CLOUDFLARE_API_TOKEN')
    account_id = os.getenv('CLOUDFLARE_ACCOUNT_ID')

    if not api_token or not account_id:
        return {
            'success': False,
            'error': 'Cloudflare credentials not configured. Set CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID in .env'
        }

    syncer = CloudflareSync(api_token, account_id)
    return syncer.sync_all(wiki_root)
