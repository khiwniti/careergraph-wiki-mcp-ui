/**
 * Markdown parser for wiki pages
 * Handles frontmatter extraction and markdown processing
 */

import matter from 'gray-matter';

export interface WikiPage {
  slug: string;
  title: string;
  content: string;
  frontmatter: {
    title: string;
    created?: string;
    updated?: string;
    tags?: string[];
    type?: string;
    provider?: string;
  };
  path: string;
}

/**
 * Parse a markdown file with frontmatter
 */
export function parseMarkdown(content: string, path: string): WikiPage {
  const { data, content: body } = matter(content);
  
  // Extract slug from path
  const slug = path
    .replace(/\.md$/, '')
    .replace(/\.markdown$/, '')
    .replace(/^.*\//, '')
    .replace(/\//g, '-');
  
  return {
    slug,
    title: data.title || slug,
    content: body,
    frontmatter: {
      title: data.title || '',
      created: data.created,
      updated: data.updated,
      tags: data.tags,
      type: data.type,
      provider: data.provider,
    },
    path,
  };
}

/**
 * Serialize a wiki page to markdown with frontmatter
 */
export function serializeWikiPage(page: WikiPage): string {
  const frontmatter = {
    title: page.frontmatter.title,
    ...(page.frontmatter.created && { created: page.frontmatter.created }),
    ...(page.frontmatter.updated && { updated: page.frontmatter.updated }),
    ...(page.frontmatter.tags && { tags: page.frontmatter.tags }),
    ...(page.frontmatter.type && { type: page.frontmatter.type }),
    ...(page.frontmatter.provider && { provider: page.frontmatter.provider }),
  };
  
  return matter.stringify(page.content, frontmatter);
}

/**
 * Extract wikilinks from content
 * Matches [[link]] and [[link|text]] patterns
 */
export function extractWikilinks(content: string): string[] {
  const links: string[] = [];
  const regex = /\[\[([^\]|]+)(?:\|[^\]]*)?\]\]/g;
  let match;
  
  while ((match = regex.exec(content)) !== null) {
    const link = match[1].trim();
    if (link && !links.includes(link)) {
      links.push(link);
    }
  }
  
  return links;
}

/**
 * Extract tags from content (both frontmatter and inline #tags)
 */
export function extractTags(content: string, frontmatterTags?: string[]): string[] {
  const tags = new Set<string>(frontmatterTags || []);
  
  // Extract inline #tags
  const inlineTagRegex = /#([a-zA-Z0-9-_]+)/g;
  let match;
  
  while ((match = inlineTagRegex.exec(content)) !== null) {
    tags.add(match[1]);
  }
  
  return Array.from(tags);
}

/**
 * Parse frontmatter only (without full content)
 */
export function parseFrontmatter(content: string): Record<string, any> {
  const { data } = matter(content);
  return data;
}
