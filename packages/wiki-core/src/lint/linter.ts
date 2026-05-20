// Lint rules for wiki pages
import { WikiPage } from '../parser.js';

export interface LintIssue {
  type: 'error' | 'warning' | 'info';
  code: string;
  message: string;
  path: string;
  line?: number;
  column?: number;
}

/**
 * Lint a wiki page
 */
export function lintPage(page: WikiPage): LintIssue[] {
  const issues: LintIssue[] = [];
  
  // Check for title
  if (!page.frontmatter.title) {
    issues.push({
      type: 'error',
      code: 'MISSING_TITLE',
      message: 'Page is missing a title in frontmatter',
      path: page.path,
    });
  }
  
  // Check for empty content
  if (!page.content.trim()) {
    issues.push({
      type: 'warning',
      code: 'EMPTY_CONTENT',
      message: 'Page has no content',
      path: page.path,
    });
  }
  
  return issues;
}

/**
 * Lint multiple pages
 */
export function lintPages(pages: WikiPage[]): LintIssue[] {
  return pages.flatMap(page => lintPage(page));
}
