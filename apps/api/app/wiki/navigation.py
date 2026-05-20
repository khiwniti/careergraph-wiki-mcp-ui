"""
Wiki Navigation Service

Handles index.md and log.md updates when pages are created, updated, or deleted.
"""
import os
from datetime import datetime
from pathlib import Path
from typing import Optional


def update_index(wiki_root: str, pages: list[dict]) -> str:
    """
    Update the index.md file with current pages.
    
    Args:
        wiki_root: Path to wiki root directory
        pages: List of page dicts with 'path', 'title', 'type' keys
    
    Returns:
        Path to updated index file
    """
    index_path = Path(wiki_root) / 'index.md'
    
    # Group pages by type
    by_type: dict[str, list[dict]] = {}
    for page in pages:
        page_type = page.get('type', 'other')
        if page_type not in by_type:
            by_type[page_type] = []
        by_type[page_type].append(page)
    
    # Generate index content
    lines = [
        '# Wiki Index',
        '',
        'Auto-generated index of all wiki pages.',
        '',
        '<!-- This file is auto-generated. Do not edit manually. -->',
        '',
    ]
    
    for page_type, type_pages in sorted(by_type.items()):
        lines.append(f'## {page_type.title()}s')
        lines.append('')
        for page in sorted(type_pages, key=lambda p: p.get('title', '')):
            title = page.get('title', page.get('path', ''))
            path = page.get('path', '')
            tags = page.get('tags', [])
            tags_str = f' - {", ".join(tags)}' if tags else ''
            lines.append(f'- [{title}]({path}){tags_str}')
        lines.append('')
    
    # Add statistics
    lines.extend([
        '## Statistics',
        '',
        f'- Total Pages: {len(pages)}',
        f'- Last Updated: {datetime.utcnow().isoformat()}Z',
    ])
    
    content = '\n'.join(lines)
    index_path.write_text(content)
    
    return str(index_path)


def log_change(
    wiki_root: str,
    operation: str,
    page_path: str,
    summary: Optional[str] = None,
    details: Optional[str] = None
) -> str:
    """
    Log a wiki change to log.md.
    
    Args:
        wiki_root: Path to wiki root directory
        operation: CREATE, UPDATE, or DELETE
        page_path: Path of the affected page
        summary: Optional summary of changes
        details: Optional additional details
    
    Returns:
        Path to log file
    """
    log_path = Path(wiki_root) / 'log.md'
    timestamp = datetime.utcnow().isoformat() + 'Z'
    
    # Read existing log
    if log_path.exists():
        content = log_path.read_text()
        
        # Find the "## Recent Changes" section
        if '## Recent Changes' in content:
            header, rest = content.split('## Recent Changes', 1)
            if '\n\n' in rest:
                _, body = rest.split('\n\n', 1)
                existing_entries = body.strip()
            else:
                existing_entries = rest.strip()
        else:
            header = content
            existing_entries = ''
    else:
        header = '# Wiki Change Log\n\nAuto-generated log of all wiki changes.\n\n<!-- This file is auto-generated. Do not edit manually. -->\n\n## Recent Changes'
        existing_entries = ''
    
    # Create new entry
    summary_text = f' - {summary}' if summary else ''
    details_text = f'\n  {details}' if details else ''
    new_entry = f'- **{timestamp}** [{operation}] {page_path}{summary_text}{details_text}'
    
    # Prepend new entry
    if existing_entries:
        new_content = f"{header}\n\n{new_entry}\n{existing_entries}"
    else:
        new_content = f"{header}\n\n{new_entry}"
    
    # Add format section if not present
    if '## Format' not in new_content:
        new_content += '\n\n## Format\n\nEach entry includes:\n- Timestamp\n- Operation (CREATE, UPDATE, DELETE)\n- Page path\n- Summary\n'
    
    log_path.write_text(new_content)
    
    return str(log_path)


def remove_from_index(wiki_root: str, page_path: str) -> str:
    """
    Remove a page from the index (called after deletion).
    This is handled by rebuild_index which regenerates from scratch.
    """
    # Index is regenerated from current state, so no action needed here
    # The next rebuild_index call will not include the deleted page
    index_path = Path(wiki_root) / 'index.md'
    return str(index_path)
