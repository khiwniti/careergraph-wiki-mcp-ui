"""
Tests for Python markdown parser
"""
import pytest
from app.wiki.parser import (
    parse_frontmatter,
    parse_markdown,
    serialize_wiki_page,
    extract_wikilinks,
    extract_tags,
    parse_frontmatter_only,
)


class TestParseFrontmatter:
    """Tests for parse_frontmatter function"""
    
    def test_parse_simple_frontmatter(self):
        content = """---
title: Test Page
created: 2024-01-01
---

Content here.
"""
        frontmatter, body = parse_frontmatter(content)
        
        assert frontmatter['title'] == 'Test Page'
        assert frontmatter['created'] == '2024-01-01'
        assert 'Test Page' not in body
        assert 'Content here.' in body
    
    def test_parse_list_frontmatter(self):
        content = """---
title: Test
tags: ['tag1', 'tag2']
---

Body.
"""
        frontmatter, body = parse_frontmatter(content)
        
        assert frontmatter['tags'] == ['tag1', 'tag2']
    
    def test_parse_no_frontmatter(self):
        content = "No frontmatter here."
        frontmatter, body = parse_frontmatter(content)
        
        assert frontmatter == {}
        assert body == content


class TestParseMarkdown:
    """Tests for parse_markdown function"""
    
    def test_parse_complete_page(self):
        content = """---
title: My Project
type: project
tags: ['python', 'api']
---

# My Project

Description here.
"""
        result = parse_markdown(content, '/wiki/projects/my-project.md')
        
        assert result['slug'] == 'my-project'
        assert result['frontmatter']['title'] == 'My Project'
        assert result['frontmatter']['type'] == 'project'
        assert 'python' in result['frontmatter']['tags']
        assert 'My Project' in result['content']
    
    def test_slug_from_nested_path(self):
        content = "---\ntitle: Test\n---\nContent"
        result = parse_markdown(content, '/wiki/deep/nested/path.md')
        
        assert result['slug'] == 'path'


class TestSerializeWikiPage:
    """Tests for serialize_wiki_page function"""
    
    def test_serialize_with_frontmatter(self):
        page = {
            'slug': 'test',
            'title': 'Test',
            'content': 'Content here',
            'frontmatter': {
                'title': 'Test Page',
                'tags': ['test', 'demo'],
            },
            'path': '/wiki/test.md',
        }
        
        serialized = serialize_wiki_page(page)
        
        assert 'title: Test Page' in serialized
        assert 'Content here' in serialized
    
    def test_round_trip(self):
        original = {
            'slug': 'test',
            'title': 'Test',
            'content': 'Content',
            'frontmatter': {
                'title': 'Test Page',
                'created': '2024-01-01',
            },
            'path': '/wiki/test.md',
        }
        
        serialized = serialize_wiki_page(original)
        parsed = parse_markdown(serialized, '/wiki/test.md')
        
        assert parsed['frontmatter']['title'] == original['frontmatter']['title']


class TestExtractWikilinks:
    """Tests for extract_wikilinks function"""
    
    def test_extract_simple_link(self):
        content = 'Check out [[My Page]] for more.'
        links = extract_wikilinks(content)
        
        assert links == ['My Page']
    
    def test_extract_link_with_display_text(self):
        content = 'See [[my-page|My Page]] for details.'
        links = extract_wikilinks(content)
        
        assert links == ['my-page']
    
    def test_extract_multiple_unique(self):
        content = '[[Page 1]] and [[Page 2]] and [[Page 1]]'
        links = extract_wikilinks(content)
        
        assert links == ['Page 1', 'Page 2']
    
    def test_no_links(self):
        content = 'No links here.'
        links = extract_wikilinks(content)
        
        assert links == []


class TestExtractTags:
    """Tests for extract_tags function"""
    
    def test_extract_inline_tags(self):
        content = 'This is #typescript and #nodejs content'
        tags = extract_tags(content)
        
        assert 'typescript' in tags
        assert 'nodejs' in tags
    
    def test_merge_frontmatter_tags(self):
        content = 'Content with #inline'
        tags = extract_tags(content, ['frontmatter'])
        
        assert 'frontmatter' in tags
        assert 'inline' in tags


class TestParseFrontmatterOnly:
    """Tests for parse_frontmatter_only function"""
    
    def test_parse_only_frontmatter(self):
        content = """---
title: Test
value: 123
---

Content here.
"""
        data = parse_frontmatter_only(content)
        
        assert data['title'] == 'Test'
        assert data['value'] == '123'
