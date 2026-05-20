"""
API Contract Tests for Wiki CRUD Operations

These tests verify the API contract for wiki page operations.
They ensure the API behaves correctly for create, read, update, delete operations.
"""
import pytest
import os
import tempfile
from pathlib import Path
from fastapi.testclient import TestClient

# Set up test environment
os.environ['WIKI_ROOT'] = tempfile.mkdtemp()


@pytest.fixture
def client():
    """Create test client with fresh wiki root"""
    from app.main import app
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_page():
    """Sample page data for tests"""
    return {
        'slug': 'test-page',
        'title': 'Test Page',
        'content': '# Test\n\nThis is test content.',
        'tags': ['test', 'demo'],
        'type': 'demo'
    }


class TestWikiPagesList:
    """Tests for GET /wiki/pages"""
    
    def test_list_empty_wiki(self, client):
        """Should return empty list for empty wiki"""
        response = client.get('/wiki/pages')
        assert response.status_code == 200
        assert response.json() == []


class TestWikiPagesCreate:
    """Tests for POST /wiki/pages"""
    
    def test_create_page(self, client, sample_page):
        """Should create a new page"""
        response = client.post('/wiki/pages', json=sample_page)
        assert response.status_code == 200
        data = response.json()
        assert data['slug'] == sample_page['slug']
        assert data['title'] == sample_page['title']
    
    def test_create_duplicate_page(self, client, sample_page):
        """Should reject duplicate page creation"""
        # Create first page
        client.post('/wiki/pages', json=sample_page)
        
        # Try to create again
        response = client.post('/wiki/pages', json=sample_page)
        assert response.status_code == 409  # Conflict
    
    def test_create_page_invalid_slug(self, client):
        """Should reject invalid slug"""
        page = {
            'slug': '../etc/passwd',  # Path traversal attempt
            'title': 'Bad Page',
            'content': 'Content'
        }
        response = client.post('/wiki/pages', json=page)
        assert response.status_code == 400
    
    def test_create_page_missing_title(self, client):
        """Should handle missing title"""
        page = {
            'slug': 'test',
            'content': 'Content'
        }
        # May fail validation or use default
        response = client.post('/wiki/pages', json=page)
        # Either 200 (default title) or 400 (validation error) is acceptable
        assert response.status_code in [200, 400]


class TestWikiPagesRead:
    """Tests for GET /wiki/pages/{slug}"""
    
    def test_read_existing_page(self, client, sample_page):
        """Should read existing page"""
        # Create page first
        client.post('/wiki/pages', json=sample_page)
        
        # Read it back
        response = client.get(f"/wiki/pages/{sample_page['slug']}")
        assert response.status_code == 200
        data = response.json()
        assert data['slug'] == sample_page['slug']
        assert data['frontmatter']['title'] == sample_page['title']
    
    def test_read_nonexistent_page(self, client):
        """Should return 404 for nonexistent page"""
        response = client.get('/wiki/pages/nonexistent')
        assert response.status_code == 404


class TestWikiPagesUpdate:
    """Tests for PUT /wiki/pages/{slug}"""
    
    def test_update_page(self, client, sample_page):
        """Should update existing page"""
        # Create page first
        client.post('/wiki/pages', json=sample_page)
        
        # Update it
        update_data = {
            'title': 'Updated Title',
            'content': '# Updated\n\nNew content'
        }
        response = client.put(f"/wiki/pages/{sample_page['slug']}", json=update_data)
        assert response.status_code == 200
        
        # Verify update
        get_response = client.get(f"/wiki/pages/{sample_page['slug']}")
        data = get_response.json()
        assert data['frontmatter']['title'] == 'Updated Title'
    
    def test_update_nonexistent_page(self, client):
        """Should return 404 for updating nonexistent page"""
        response = client.put('/wiki/pages/nonexistent', json={'title': 'Test'})
        assert response.status_code == 404


class TestWikiPagesDelete:
    """Tests for DELETE /wiki/pages/{slug}"""
    
    def test_delete_page(self, client, sample_page):
        """Should delete existing page"""
        # Create page first
        client.post('/wiki/pages', json=sample_page)
        
        # Delete it
        response = client.delete(f"/wiki/pages/{sample_page['slug']}")
        assert response.status_code == 200
        
        # Verify deletion
        get_response = client.get(f"/wiki/pages/{sample_page['slug']}")
        assert get_response.status_code == 404
    
    def test_delete_nonexistent_page(self, client):
        """Should return 404 for deleting nonexistent page"""
        response = client.delete('/wiki/pages/nonexistent')
        assert response.status_code == 404


class TestWikiLint:
    """Tests for POST /wiki/lint"""
    
    def test_lint_wiki(self, client, sample_page):
        """Should lint wiki pages"""
        # Create a page
        client.post('/wiki/pages', json=sample_page)
        
        # Run lint
        response = client.post('/wiki/lint')
        assert response.status_code == 200
        data = response.json()
        assert 'issues' in data


class TestWikiReindex:
    """Tests for POST /wiki/reindex"""
    
    def test_reindex_wiki(self, client, sample_page):
        """Should reindex wiki"""
        # Create a page
        client.post('/wiki/pages', json=sample_page)
        
        # Run reindex
        response = client.post('/wiki/reindex')
        assert response.status_code == 200
        data = response.json()
        assert 'success' in data or 'pages_indexed' in data
