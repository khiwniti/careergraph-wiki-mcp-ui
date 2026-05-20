"""
Wiki path safety utilities - Python implementation
Prevents path traversal attacks and ensures safe file operations
"""
import os
import re
from pathlib import Path
from typing import Tuple


UNSAFE_CHARS = ['..', '/', '\\', ':', '*', '?', '"', '<', '>', '|']


def is_path_safe(input_path: str) -> bool:
    """Check if a path contains unsafe patterns"""
    # Check for path traversal
    if '../' in input_path or '..\\' in input_path:
        return False
    
    # Check for unsafe characters
    for char in UNSAFE_CHARS:
        if char in input_path:
            return False
    
    # Check for absolute paths
    if os.path.isabs(input_path):
        return False
    
    return True


def sanitize_slug(slug: str) -> str:
    """Sanitize a slug for safe file use"""
    # Remove unsafe characters
    sanitized = re.sub(r'[^a-zA-Z0-9-_.]', '-', slug)
    
    # Normalize multiple dashes
    sanitized = re.sub(r'-+', '-', sanitized)
    
    # Remove leading/trailing dashes
    sanitized = sanitized.strip('-')
    
    return sanitized


def validate_slug(slug: str) -> Tuple[bool, str]:
    """
    Validate a wiki page slug.
    Returns (is_valid, error_message)
    """
    if not slug:
        return False, 'Slug is required'
    
    if len(slug) > 200:
        return False, 'Slug is too long (max 200 chars)'
    
    if not re.match(r'^[a-zA-Z0-9-_./]+$', slug):
        return False, 'Slug contains invalid characters'
    
    if slug.startswith('/') or slug.endswith('/'):
        return False, 'Slug cannot start or end with /'
    
    return True, ''


def resolve_wiki_path(wiki_root: str, slug: str) -> str:
    """
    Resolve a wiki path safely relative to wiki root.
    Raises ValueError if path traversal is detected.
    """
    # Normalize the slug
    normalized = slug.lstrip('./')
    
    # Resolve the full path
    resolved = os.path.abspath(os.path.join(wiki_root, normalized))
    wiki_root_abs = os.path.abspath(wiki_root)
    
    # Ensure resolved path is within wiki root
    if not resolved.startswith(wiki_root_abs):
        raise ValueError('Path traversal attempt detected')
    
    return resolved


def get_extension(filename: str) -> str:
    """Extract file extension safely"""
    _, ext = os.path.splitext(filename)
    return ext.lower()


def is_wiki_file(filename: str) -> bool:
    """Check if file is a valid wiki markdown file"""
    ext = get_extension(filename)
    return ext in ['.md', '.markdown']


def ensure_wiki_directory_structure(wiki_root: str) -> None:
    """Ensure wiki directory structure exists"""
    subdirs = ['raw', 'entities', 'projects', 'skills', 'career', 'queries']
    
    for subdir in subdirs:
        dir_path = os.path.join(wiki_root, subdir)
        os.makedirs(dir_path, exist_ok=True)
