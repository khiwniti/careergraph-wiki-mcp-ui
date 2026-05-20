#!/usr/bin/env python3
"""
Export Wiki Data for Graph RAG Resume Agent

This script exports wiki pages and graph data from careergraph-wiki-mcp-ui
into a format that can be consumed by graph-rag-resume-agent.

The export includes:
- Repository data (from GitHub sync)
- Project data (from Vercel sync)
- Worker/Zone data (from Cloudflare sync)
- Conversation artifacts (if available)
"""

import json
import os
import glob
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime


def parse_markdown_frontmatter(content: str) -> Dict[str, Any]:
    """Parse markdown frontmatter."""
    if not content.startswith('---'):
        return {}

    # Extract frontmatter
    end = content.find('---', 3)
    if end == -1:
        return {}

    frontmatter = content[4:end].strip()
    result = {}

    for line in frontmatter.split('\n'):
        if ':' in line:
            key, value = line.split(':', 1)
            key = key.strip()
            value = value.strip()

            # Parse value type
            if value.startswith('[') and value.endswith(']'):
                # Parse list
                inner = value[1:-1].strip()
                if inner:
                    result[key] = [item.strip() for item in inner.split(',')]
                else:
                    result[key] = []
            elif value.isdigit():
                result[key] = int(value)
            elif value.lower() in ('true', 'false'):
                result[key] = value.lower() == 'true'
            else:
                result[key] = value

    return result


def extract_content(content: str) -> str:
    """Extract content after frontmatter."""
    if not content.startswith('---'):
        return content

    end = content.find('---', 3)
    if end == -1:
        return content

    return content[end + 3:].strip()


def export_wiki_pages(wiki_root: str) -> Dict[str, Any]:
    """Export all wiki pages."""
    print(f"Exporting wiki pages from {wiki_root}")

    pages = []
    pattern = f"{wiki_root}/**/*.md"

    for file_path in glob.glob(pattern, recursive=True):
        # Skip special files
        if '/_' in file_path or file_path.endswith('.md.bak') or '/.next' in file_path:
            continue

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            frontmatter = parse_markdown_frontmatter(content)
            page_content = extract_content(content)

            # Calculate relative slug
            slug = os.path.relpath(file_path, wiki_root).replace('.md', '')

            pages.append({
                'slug': slug,
                'title': frontmatter.get('title', 'Untitled'),
                'type': frontmatter.get('type', 'page'),
                'tags': frontmatter.get('tags', []),
                'content': page_content,
                'metadata': frontmatter,
                'path': file_path,
            })
        except Exception as e:
            print(f"  ⚠️ Error reading {file_path}: {e}")

    print(f"  ✓ Exported {len(pages)} wiki pages")

    return {
        'pages': pages,
        'exported_at': datetime.utcnow().isoformat(),
    }


def export_graph_data(graph_endpoint: str) -> Dict[str, Any]:
    """Export graph data from API endpoint."""
    print(f"Fetching graph data from {graph_endpoint}")

    try:
        import requests
        response = requests.get(graph_endpoint, timeout=30)
        response.raise_for_status()
        data = response.json()

        print(f"  ✓ Exported graph with {len(data.get('nodes', []))} nodes and {len(data.get('edges', []))} edges")

        return {
            'nodes': data.get('nodes', []),
            'edges': data.get('edges', []),
            'fetched_at': datetime.utcnow().isoformat(),
        }
    except Exception as e:
        print(f"  ⚠️ Error fetching graph: {e}")
        return {'nodes': [], 'edges': [], 'error': str(e)}


def export_repos(api_base: str) -> Dict[str, Any]:
    """Export repository data from API."""
    print(f"Fetching repository data from {api_base}/repos")

    try:
        import requests
        response = requests.get(f"{api_base}/repos", timeout=30)
        response.raise_for_status()
        data = response.json()

        repos = data.get('repositories', []) if isinstance(data, dict) else data

        print(f"  ✓ Exported {len(repos)} repositories")

        return {
            'repositories': repos,
            'fetched_at': datetime.utcnow().isoformat(),
        }
    except Exception as e:
        print(f"  ⚠️ Error fetching repos: {e}")
        return {'repositories': [], 'error': str(e)}


def main():
    """Main export function."""
    import argparse

    parser = argparse.ArgumentParser(description="Export wiki data for Graph RAG")
    parser.add_argument(
        "--output",
        default="exported_wiki_data.json",
        help="Output file path"
    )
    parser.add_argument(
        "--wiki-root",
        default="/teamspace/studios/this_studio/careergraph-wiki-mcp-ui/wiki",
        help="Wiki root directory"
    )
    parser.add_argument(
        "--api-base",
        default="http://localhost:8000/api",
        help="API base URL"
    )
    parser.add_argument(
        "--export-graph",
        action="store_true",
        help="Also export graph data from API"
    )

    args = parser.parse_args()

    export_data = {
        'version': '1.0',
        'source': 'careergraph-wiki-mcp-ui',
        'exported_at': datetime.utcnow().isoformat(),
    }

    # Export wiki pages
    export_data['wiki_pages'] = export_wiki_pages(args.wiki_root)

    # Optionally export graph
    if args.export_graph:
        export_data['graph'] = export_graph_data(f"{args.api_base}/graph")

    # Export repos
    export_data['repos'] = export_repos(args.api_base)

    # Save export
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(export_data, f, indent=2, default=str)

    print(f"\n✅ Export complete: {output_path}")
    print(f"   - Wiki pages: {len(export_data['wiki_pages'].get('pages', []))}")
    print(f"   - Repositories: {len(export_data['repos'].get('repositories', []))}")
    if 'graph' in export_data:
        print(f"   - Graph nodes: {len(export_data['graph'].get('nodes', []))}")
        print(f"   - Graph edges: {len(export_data['graph'].get('edges', []))}")


if __name__ == "__main__":
    main()
