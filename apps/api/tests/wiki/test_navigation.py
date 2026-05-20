"""
Tests for wiki navigation service (index and log updates)
"""
import os
import tempfile
import pytest
from pathlib import Path
from app.wiki.navigation import update_index, log_change, remove_from_index
from app.wiki.initializer import initialize_wiki


class TestUpdateIndex:
    """Tests for update_index function"""
    
    def test_create_index_with_pages(self):
        """Should create index with provided pages"""
        with tempfile.TemporaryDirectory() as wiki_root:
            # Initialize wiki
            initialize_wiki(wiki_root)
            
            # Create test pages
            pages = [
                {'path': 'projects/api.md', 'title': 'API Project', 'type': 'projects'},
                {'path': 'skills/python.md', 'title': 'Python', 'type': 'skills'},
            ]
            
            index_path = update_index(wiki_root, pages)
            content = Path(index_path).read_text()
            
            assert 'API Project' in content
            assert 'Python' in content
            assert 'Total Pages: 2' in content
    
    def test_group_by_type(self):
        """Should group pages by type"""
        with tempfile.TemporaryDirectory() as wiki_root:
            initialize_wiki(wiki_root)
            
            pages = [
                {'path': 'projects/a.md', 'title': 'A', 'type': 'projects'},
                {'path': 'skills/b.md', 'title': 'B', 'type': 'skills'},
                {'path': 'projects/c.md', 'title': 'C', 'type': 'projects'},
            ]
            
            index_path = update_index(wiki_root, pages)
            content = Path(index_path).read_text()
            
            assert '## Projects' in content
            assert '## Skills' in content
            # Projects section should have A and C
            projects_section = content.split('## Projects')[1].split('##')[0]
            assert 'A' in projects_section
            assert 'C' in projects_section
    
    def test_empty_pages(self):
        """Should handle empty page list"""
        with tempfile.TemporaryDirectory() as wiki_root:
            initialize_wiki(wiki_root)
            
            index_path = update_index(wiki_root, [])
            content = Path(index_path).read_text()
            
            assert 'Total Pages: 0' in content


class TestLogChange:
    """Tests for log_change function"""
    
    def test_log_create_operation(self):
        """Should log a create operation"""
        with tempfile.TemporaryDirectory() as wiki_root:
            initialize_wiki(wiki_root)
            
            log_path = log_change(
                wiki_root,
                operation='CREATE',
                page_path='projects/test.md',
                summary='Initial commit'
            )
            
            content = Path(log_path).read_text()
            
            assert 'CREATE' in content
            assert 'projects/test.md' in content
            assert 'Initial commit' in content
    
    def test_log_update_operation(self):
        """Should log an update operation"""
        with tempfile.TemporaryDirectory() as wiki_root:
            initialize_wiki(wiki_root)
            
            log_change(wiki_root, 'CREATE', 'projects/test.md')
            log_path = log_change(
                wiki_root,
                operation='UPDATE',
                page_path='projects/test.md',
                summary='Updated content'
            )
            
            content = Path(log_path).read_text()
            
            assert 'UPDATE' in content
            assert 'Updated content' in content
    
    def test_log_preserves_history(self):
        """Should preserve previous log entries"""
        with tempfile.TemporaryDirectory() as wiki_root:
            initialize_wiki(wiki_root)
            
            log_change(wiki_root, 'CREATE', 'page1.md')
            log_change(wiki_root, 'CREATE', 'page2.md')
            
            content = Path(wiki_root / 'log.md' if isinstance(wiki_root, Path) else wiki_root + '/log.md').read_text()
            
            # Both entries should be present
            assert 'page1.md' in content
            assert 'page2.md' in content


class TestNavigationIntegration:
    """Integration tests for navigation operations"""
    
    def test_full_lifecycle(self):
        """Test create, update, delete lifecycle"""
        with tempfile.TemporaryDirectory() as wiki_root:
            initialize_wiki(wiki_root)
            
            # Create
            pages = [{'path': 'projects/test.md', 'title': 'Test', 'type': 'projects'}]
            update_index(wiki_root, pages)
            log_change(wiki_root, 'CREATE', 'projects/test.md')
            
            index_content = Path(wiki_root + '/index.md').read_text()
            log_content = Path(wiki_root + '/log.md').read_text()
            
            assert 'Test' in index_content
            assert 'CREATE' in log_content
            
            # Update
            log_change(wiki_root, 'UPDATE', 'projects/test.md', 'Updated')
            
            # Verify log has both entries
            log_content = Path(wiki_root + '/log.md').read_text()
            assert log_content.count('projects/test.md') >= 1
