"""
Wiki CRUD Integration Tests

Integration tests that verify the full wiki CRUD flow including file system operations.
"""
import pytest
import os
import tempfile
from pathlib import Path


class TestWikiCRUDFlow:
    """End-to-end wiki CRUD flow tests"""
    
    @pytest.fixture
    def wiki_root(self):
        """Create temporary wiki root"""
        root = tempfile.mkdtemp()
        os.environ['WIKI_ROOT'] = root
        yield root
        # Cleanup
        os.environ.pop('WIKI_ROOT', None)
    
    def test_full_crud_lifecycle(self, wiki_root):
        """Test create, read, update, delete lifecycle"""
        from app.wiki.initializer import initialize_wiki
        from app.wiki.parser import parse_markdown, serialize_wiki_page
        
        # Initialize
        result = initialize_wiki(wiki_root)
        assert result['initialized']
        
        # Create
        page_path = f"{wiki_root}/test.md"
        content = """---
title: Test Page
type: test
tags: [demo, test]
---

# Test Content

This is test content.
"""
        with open(page_path, 'w') as f:
            f.write(content)
        
        # Read
        assert os.path.exists(page_path)
        with open(page_path, 'r') as f:
            page = parse_markdown(f.read(), page_path)
        
        assert page['frontmatter']['title'] == 'Test Page'
        
        # Update
        page['frontmatter']['title'] = 'Updated Title'
        page['content'] = '# Updated\n\nNew content'
        
        with open(page_path, 'w') as f:
            f.write(serialize_wiki_page(page))
        
        # Verify update
        with open(page_path, 'r') as f:
            updated = parse_markdown(f.read(), page_path)
        
        assert updated['frontmatter']['title'] == 'Updated Title'
        
        # Delete
        os.remove(page_path)
        assert not os.path.exists(page_path)
    
    def test_index_log_updates(self, wiki_root):
        """Test that index and log are updated on operations"""
        from app.wiki.initializer import initialize_wiki
        from app.wiki.navigation import update_index, log_change
        
        # Initialize
        initialize_wiki(wiki_root)
        
        # Create test pages
        pages = [
            {'path': 'projects/a.md', 'title': 'Project A', 'type': 'projects'},
            {'path': 'skills/b.md', 'title': 'Skill B', 'type': 'skills'},
        ]
        
        # Update index
        update_index(wiki_root, pages)
        
        # Verify index
        index_path = Path(wiki_root) / 'index.md'
        assert index_path.exists()
        index_content = index_path.read_text()
        assert 'Project A' in index_content
        assert 'Skill B' in index_content
        
        # Log operations
        log_change(wiki_root, 'CREATE', 'projects/a.md', 'Test creation')
        log_change(wiki_root, 'CREATE', 'skills/b.md', 'Test creation')
        
        # Verify log
        log_path = Path(wiki_root) / 'log.md'
        assert log_path.exists()
        log_content = log_path.read_text()
        assert 'CREATE' in log_content
        assert 'projects/a.md' in log_content


class TestWikiPathSafety:
    """Test path safety in CRUD operations"""
    
    def test_path_traversal_prevention(self):
        """Test that path traversal is prevented"""
        from app.wiki.path_safety import validate_slug, resolve_wiki_path
        
        # These should fail
        assert not validate_slug('../etc/passwd')[0]
        assert not validate_slug('..\\windows\\system32')[0]
        
        # These should pass
        assert validate_slug('projects/my-project')[0]
        assert validate_slug('skills/python')[0]


class TestWikiParser:
    """Test wiki parsing in CRUD operations"""
    
    def test_parse_and_serialize_roundtrip(self):
        """Test that parse -> serialize -> parse preserves data"""
        from app.wiki.parser import parse_markdown, serialize_wiki_page
        
        original = """---
title: Test
type: demo
tags: [a, b]
---

# Content

Test content.
"""
        # Parse
        parsed = parse_markdown(original, '/wiki/test.md')
        
        # Serialize
        serialized = serialize_wiki_page(parsed)
        
        # Parse again
        reparsed = parse_markdown(serialized, '/wiki/test.md')
        
        # Verify
        assert reparsed['frontmatter']['title'] == parsed['frontmatter']['title']
        assert reparsed['frontmatter']['type'] == parsed['frontmatter']['type']
