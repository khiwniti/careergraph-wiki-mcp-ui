"""
Wiki router

Endpoints:
- GET /pages - List pages
- POST /pages - Create page
- GET /pages/{slug} - Get page
- PUT /pages/{slug} - Update page
- DELETE /pages/{slug} - Delete page
- GET /graph - Get knowledge graph
- POST /lint - Lint wiki
- POST /reindex - Reindex wiki
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
import os
import glob

from app.models.wiki import WikiPage, CreateWikiPageRequest, UpdateWikiPageRequest
from app.wiki.path_safety import validate_slug, resolve_wiki_path
from app.wiki.parser import parse_markdown
from app.wiki.initializer import initialize_wiki
from app.wiki.navigation import update_index, log_change
from app.wiki.graph import build_graph, filter_graph as filter_graph_func
from app.services.github_sync import sync_github_repos
from app.services.vercel_sync import sync_vercel_projects
from app.services.cloudflare_sync import sync_cloudflare_resources

router = APIRouter()

WIKI_ROOT = os.getenv('WIKI_ROOT', '/teamspace/studios/this_studio/careergraph-wiki-mcp-ui/wiki')


@router.get("/pages")
async def list_pages() -> List[dict]:
    """List all wiki pages by scanning the wiki directory."""
    pages = []

    # Scan for all .md files in wiki root and subdirectories (excluding special files)
    pattern = f"{WIKI_ROOT}/**/*.md"
    for file_path in glob.glob(pattern, recursive=True):
        # Skip special files and hidden directories
        if '/_' in file_path or file_path.endswith('.md.bak') or '/.next' in file_path:
            continue

        try:
            with open(file_path, 'r') as f:
                content = f.read()
            parsed = parse_markdown(content, file_path)
            slug = os.path.relpath(file_path, WIKI_ROOT).replace('.md', '')
            pages.append({
                'slug': slug,
                'title': parsed.get('title', 'Untitled'),
                'type': parsed.get('type', 'page'),
                'tags': parsed.get('tags', []),
                'path': file_path
            })
        except Exception as e:
            # Skip files that can't be parsed
            continue

    return pages


@router.post("/pages")
async def create_page(request: CreateWikiPageRequest) -> dict:
    """Create a new wiki page."""
    validation = validate_slug(request.slug)
    if not validation['valid']:
        raise HTTPException(status_code=400, detail=validation.get('error'))

    initialize_wiki(WIKI_ROOT)
    page_path = f"{WIKI_ROOT}/{request.slug}.md"

    if os.path.exists(page_path):
        raise HTTPException(status_code=409, detail="Page already exists")

    # Create content
    content = f"---\ntitle: {request.title}\n"
    if request.type:
        content += f"type: {request.type}\n"
    if request.tags:
        content += f"tags: {request.tags}\n"
    content += f"---\n\n{request.content}"

    with open(page_path, 'w') as f:
        f.write(content)

    log_change(WIKI_ROOT, 'CREATE', request.slug)

    return {'slug': request.slug, 'title': request.title, 'path': page_path}


@router.get("/pages/{slug:path}")
async def get_page(slug: str) -> dict:
    """Get a wiki page by slug."""
    validation = validate_slug(slug)
    if not validation['valid']:
        raise HTTPException(status_code=400, detail=validation.get('error'))

    page_path = f"{WIKI_ROOT}/{slug}.md"

    if not os.path.exists(page_path):
        raise HTTPException(status_code=404, detail="Page not found")

    with open(page_path, 'r') as f:
        content = f.read()

    return parse_markdown(content, page_path)


@router.put("/pages/{slug:path}")
async def update_page(slug: str, request: UpdateWikiPageRequest) -> dict:
    """Update a wiki page."""
    page_path = f"{WIKI_ROOT}/{slug}.md"

    if not os.path.exists(page_path):
        raise HTTPException(status_code=404, detail="Page not found")

    # TODO: Implement update logic
    return {'slug': slug, 'updated': True}


@router.delete("/pages/{slug:path}")
async def delete_page(slug: str) -> dict:
    """Delete a wiki page."""
    page_path = f"{WIKI_ROOT}/{slug}.md"

    if not os.path.exists(page_path):
        raise HTTPException(status_code=404, detail="Page not found")

    os.remove(page_path)
    log_change(WIKI_ROOT, 'DELETE', slug)

    return {'success': True, 'slug': slug}


@router.get("/graph")
async def get_graph(
    types: Optional[str] = Query(None),
    tags: Optional[str] = Query(None),
    providers: Optional[str] = Query(None)
) -> dict:
    """
    Get knowledge graph from wiki content.

    Query params:
    - types: Comma-separated list of types to include
    - tags: Comma-separated list of tags to filter
    - providers: Comma-separated list of providers
    """
    # Collect all parsed pages
    pages = []
    pattern = f"{WIKI_ROOT}/**/*.md"
    for file_path in glob.glob(pattern, recursive=True):
        if '/_' in file_path or file_path.endswith('.md.bak') or '/.next' in file_path:
            continue
        try:
            with open(file_path, 'r') as f:
                content = f.read()
            parsed = parse_markdown(content, file_path)
            slug = os.path.relpath(file_path, WIKI_ROOT).replace('.md', '')
            parsed['slug'] = slug
            pages.append(parsed)
        except:
            continue

    # Build graph from parsed pages
    graph = build_graph(pages)

    # Apply filters if provided
    filters = {}
    if types:
        filters['types'] = [t.strip() for t in types.split(',')]
    if tags:
        filters['tags'] = [t.strip() for t in tags.split(',')]
    if providers:
        filters['providers'] = [p.strip() for p in providers.split(',')]

    if filters:
        graph = filter_graph_func(graph, filters)

    return graph


@router.post("/lint")
async def lint_wiki() -> dict:
    """Lint wiki pages."""
    return {'issues': []}


@router.post("/reindex")
async def reindex_wiki() -> dict:
    """Reindex wiki."""
    # Re-scan all pages and update index
    pages_indexed = 0
    pattern = f"{WIKI_ROOT}/**/*.md"
    for file_path in glob.glob(pattern, recursive=True):
        if '/_' in file_path or file_path.endswith('.md.bak'):
            continue
        try:
            with open(file_path, 'r') as f:
                content = f.read()
            parsed = parse_markdown(content, file_path)
            pages_indexed += 1
        except:
            continue

    return {'success': True, 'pages_indexed': pages_indexed}


@router.post("/sync/github")
async def sync_github() -> dict:
    """
    Sync repositories from GitHub to wiki.
    Requires GITHUB_TOKEN and GITHUB_OWNER in environment.
    """
    result = sync_github_repos(WIKI_ROOT)
    return result


@router.get("/repos")
async def list_repos() -> List[dict]:
    """List all synced repositories."""
    repos = []
    pattern = f"{WIKI_ROOT}/repos/**/*.md"
    for file_path in glob.glob(pattern, recursive=True):
        if '/_' in file_path or file_path.endswith('.md.bak'):
            continue
        try:
            with open(file_path, 'r') as f:
                content = f.read()
                parsed = parse_markdown(content, file_path)
                slug = os.path.relpath(file_path, WIKI_ROOT).replace('.md', '')
                repos.append({
                    'slug': slug,
                    'title': parsed.get('title', 'Untitled'),
                    'type': parsed.get('type', 'repo'),
                    'tags': parsed.get('tags', []),
                    'provider': parsed.get('provider', 'github'),
                    'status': parsed.get('status', 'unknown'),
                    'path': file_path
                })
        except:
            continue
    return repos


@router.post("/sync/vercel")
async def sync_vercel() -> dict:
    """
    Sync projects from Vercel to wiki.
    Requires VERCEL_TOKEN and VERCEL_TEAM_ID in environment.
    """
    result = sync_vercel_projects(WIKI_ROOT)
    return result


@router.post("/sync/cloudflare")
async def sync_cloudflare() -> dict:
    """
    Sync resources from Cloudflare to wiki.
    Requires CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID in environment.
    """
    result = sync_cloudflare_resources(WIKI_ROOT)
    return result


from pydantic import BaseModel

class QueryRequest(BaseModel):
    question: str
    filters: Optional[dict] = None

def _get_all_nodes():
    """Helper to get all nodes from wiki without query params."""
    pages = []
    pattern = f"{WIKI_ROOT}/**/*.md"
    for file_path in glob.glob(pattern, recursive=True):
        if '/_' in file_path or file_path.endswith('.md.bak') or '/.next' in file_path:
            continue
        try:
            with open(file_path, 'r') as f:
                content = f.read()
                parsed = parse_markdown(content, file_path)
                slug = os.path.relpath(file_path, WIKI_ROOT).replace('.md', '')
                parsed['slug'] = slug
                pages.append(parsed)
        except:
            continue
    return build_graph(pages)

@router.post("/query")
async def query_knowledge_graph(request: QueryRequest) -> dict:
    """
    Query the knowledge graph with natural language.
    This endpoint is designed for remote agents to query wiki data.
    """
    # Get all nodes
    graph_data = _get_all_nodes()
    nodes = graph_data.get('nodes', [])

    # Simple keyword matching
    question_lower = request.question.lower()
    question_words = question_lower.split()
    matched_nodes = []

    for node in nodes:
        label = node.get('label', '').lower()
        node_type = node.get('type', '') or ''
        tags = node.get('tags', []) or []
        node_id = node.get('id', '').lower()

        # Create searchable text
        searchable_text = f"{label} {node_type} {' '.join(tags)} {node_id}".lower()

        # Match keywords in question against node data
        score = 0
        match_count = sum(1 for word in question_words if word in searchable_text and len(word) > 2)
        score = match_count * 0.3

        if score > 0:
            matched_nodes.append({
                'id': node.get('id'),
                'label': node.get('label'),
                'type': node.get('type'),
                'tags': tags,
                'relevance': min(score, 1.0)
            })

    # Sort by relevance
    matched_nodes.sort(key=lambda x: x['relevance'], reverse=True)

    # Generate answer
    if matched_nodes:
        answer = f"Found {len(matched_nodes)} items matching '{request.question}'"
    else:
        answer = f"No items found matching '{request.question}'"

    return {
        'question': request.question,
        'answer': answer,
        'results': matched_nodes[:10],
        'total_matches': len(matched_nodes),
        'sources': [{'id': n['id']} for n in matched_nodes[:5]]
    }
