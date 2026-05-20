"""
Markdown parser for wiki pages
Handles frontmatter extraction and markdown processing
"""
import re
from pathlib import Path
from typing import Optional


def parse_frontmatter(content: str) -> tuple[dict, str]:
    """
    Parse YAML frontmatter from markdown content.
    Returns (frontmatter_dict, body_content)
    """
    if not content.startswith('---'):
        return {}, content
    
    # Find the closing ---
    end_match = re.search(r'\n---\n', content[4:])
    if not end_match:
        return {}, content
    
    yaml_content = content[4:end_match.start() + 4].strip()
    body = content[end_match.end() + 4:]
    
    # Simple YAML parsing for frontmatter
    frontmatter = {}
    for line in yaml_content.split('\n'):
        if ':' in line:
            key, value = line.split(':', 1)
            key = key.strip()
            value = value.strip()
            
            # Parse list syntax [item1, item2]
            if value.startswith('[') and value.endswith(']'):
                items = value[1:-1].split(',')
                frontmatter[key] = [item.strip().strip("'\"") for item in items if item.strip()]
            else:
                frontmatter[key] = value.strip("'\"")
    
    return frontmatter, body


def parse_markdown(content: str, path: str) -> dict:
    """
    Parse a markdown file with frontmatter.
    Returns a WikiPage-like dict.
    """
    frontmatter, body = parse_frontmatter(content)
    
    # Extract slug from path
    slug = Path(path).name
    if slug.endswith('.md'):
        slug = slug[:-3]
    elif slug.endswith('.markdown'):
        slug = slug[:-9]
    slug = slug.replace('/', '-')
    
    return {
        'slug': slug,
        'title': frontmatter.get('title', slug),
        'content': body,
        'frontmatter': {
            'title': frontmatter.get('title', ''),
            'created': frontmatter.get('created'),
            'updated': frontmatter.get('updated'),
            'tags': frontmatter.get('tags'),
            'type': frontmatter.get('type'),
            'provider': frontmatter.get('provider'),
        },
        'path': path,
    }


def serialize_wiki_page(page: dict) -> str:
    """
    Serialize a wiki page to markdown with frontmatter.
    """
    fm = page.get('frontmatter', {})
    
    lines = ['---', f"title: {fm.get('title', page.get('title', ''))}"]
    
    if fm.get('created'):
        lines.append(f"created: {fm['created']}")
    if fm.get('updated'):
        lines.append(f"updated: {fm['updated']}")
    if fm.get('tags'):
        tags_str = ', '.join(f"'{t}'" for t in fm['tags'])
        lines.append(f"tags: [{tags_str}]")
    if fm.get('type'):
        lines.append(f"type: {fm['type']}")
    if fm.get('provider'):
        lines.append(f"provider: {fm['provider']}")
    
    lines.extend(['---', '', page.get('content', '')])
    return '\n'.join(lines)


def extract_wikilinks(content: str) -> list[str]:
    """
    Extract wikilinks from content.
    Matches [[link]] and [[link|text]] patterns.
    """
    pattern = r'\[\[([^\]|]+)(?:\|[^\]]*)?\]\]'
    matches = re.findall(pattern, content)
    
    # Return unique links preserving order
    seen = set()
    result = []
    for link in matches:
        link = link.strip()
        if link and link not in seen:
            seen.add(link)
            result.append(link)
    
    return result


def extract_tags(content: str, frontmatter_tags: Optional[list[str]] = None) -> list[str]:
    """
    Extract tags from content (both frontmatter and inline #tags).
    """
    tags = set(frontmatter_tags or [])
    
    # Extract inline #tags
    inline_pattern = r'#([a-zA-Z0-9-_]+)'
    for match in re.finditer(inline_pattern, content):
        tags.add(match.group(1))
    
    return list(tags)


def parse_frontmatter_only(content: str) -> dict:
    """Parse frontmatter only (without full content)."""
    frontmatter, _ = parse_frontmatter(content)
    return frontmatter
