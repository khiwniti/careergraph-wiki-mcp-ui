/**
 * Tests for markdown parser
 */
import { describe, it, expect } from 'vitest';
import { 
  parseMarkdown, 
  serializeWikiPage, 
  extractWikilinks, 
  extractTags,
  parseFrontmatter,
} from '../src/parser.js';

describe('Markdown Parser', () => {
  describe('parseMarkdown', () => {
    it('should parse markdown with frontmatter', () => {
      const content = `---
title: Test Page
created: 2024-01-01
tags: [test, demo]
---

# Test Content

This is test content.
`;
      const result = parseMarkdown(content, '/wiki/test.md');
      
      expect(result.slug).toBe('test');
      expect(result.frontmatter.title).toBe('Test Page');
      expect(result.frontmatter.created).toBe('2024-01-01');
      expect(result.frontmatter.tags).toEqual(['test', 'demo']);
      expect(result.content).toContain('Test Content');
    });

    it('should handle minimal frontmatter', () => {
      const content = `---
title: Minimal
---

Content here.
`;
      const result = parseMarkdown(content, '/wiki/minimal.md');
      
      expect(result.frontmatter.title).toBe('Minimal');
      expect(result.content).toBe('Content here.\n');
    });

    it('should extract slug from nested path', () => {
      const content = `---
title: Nested
---

Content.
`;
      const result = parseMarkdown(content, '/wiki/projects/my-project.md');
      expect(result.slug).toBe('my-project');
    });
  });

  describe('serializeWikiPage', () => {
    it('should serialize page with frontmatter', () => {
      const page = {
        slug: 'test',
        title: 'Test',
        content: 'Content here',
        frontmatter: {
          title: 'Test Page',
          tags: ['test'],
        },
        path: '/wiki/test.md',
      };
      
      const serialized = serializeWikiPage(page);
      expect(serialized).toContain('title: Test Page');
      expect(serialized).toContain('Content here');
    });

    it('should round-trip correctly', () => {
      const original = {
        slug: 'test',
        title: 'Test',
        content: 'Content',
        frontmatter: {
          title: 'Test Page',
          created: '2024-01-01',
        },
        path: '/wiki/test.md',
      };
      
      const serialized = serializeWikiPage(original);
      const parsed = parseMarkdown(serialized, '/wiki/test.md');
      
      expect(parsed.frontmatter.title).toBe(original.frontmatter.title);
      expect(parsed.content.trim()).toBe(original.content);
    });
  });

  describe('extractWikilinks', () => {
    it('should extract simple wikilinks', () => {
      const content = 'Check out [[My Page]] for more info.';
      const links = extractWikilinks(content);
      expect(links).toEqual(['My Page']);
    });

    it('should extract wikilinks with display text', () => {
      const content = 'See [[my-page|My Page]] for details.';
      const links = extractWikilinks(content);
      expect(links).toEqual(['my-page']);
    });

    it('should extract multiple unique links', () => {
      const content = '[[Page 1]] and [[Page 2]] and [[Page 1]] again';
      const links = extractWikilinks(content);
      expect(links).toEqual(['Page 1', 'Page 2']);
    });

    it('should return empty array for no links', () => {
      const content = 'No links here.';
      const links = extractWikilinks(content);
      expect(links).toEqual([]);
    });
  });

  describe('extractTags', () => {
    it('should extract inline tags', () => {
      const content = 'This is #typescript and #nodejs content';
      const tags = extractTags(content);
      expect(tags).toEqual(expect.arrayContaining(['typescript', 'nodejs']));
    });

    it('should merge with frontmatter tags', () => {
      const content = 'Content with #inline tag';
      const tags = extractTags(content, ['frontmatter']);
      expect(tags).toEqual(expect.arrayContaining(['frontmatter', 'inline']));
    });
  });

  describe('parseFrontmatter', () => {
    it('should parse frontmatter only', () => {
      const content = `---
title: Test
value: 123
---

Content here.
`;
      const data = parseFrontmatter(content);
      expect(data.title).toBe('Test');
      expect(data.value).toBe(123);
    });
  });
});
