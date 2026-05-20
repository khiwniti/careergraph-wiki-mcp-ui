import { z } from 'zod';

/**
 * Wiki page schema - matches Python Pydantic model
 */
export const WikiPageSchema = z.object({
  slug: z.string().describe('URL-safe identifier for the page'),
  title: z.string().describe('Human-readable title'),
  content: z.string().describe('Markdown content body'),
  frontmatter: z.object({
    title: z.string(),
    created: z.string().optional(),
    updated: z.string().optional(),
    tags: z.array(z.string()).optional(),
    type: z.string().optional(),
    provider: z.string().optional(),
  }),
  path: z.string().describe('File system path'),
});

export type WikiPage = z.infer<typeof WikiPageSchema>;

/**
 * Wiki index entry - lightweight page reference
 */
export const WikiIndexEntrySchema = z.object({
  slug: z.string(),
  title: z.string(),
  path: z.string(),
  type: z.string().optional(),
  tags: z.array(z.string()).optional(),
});

export type WikiIndexEntry = z.infer<typeof WikiIndexEntrySchema>;

/**
 * Lint issue from wiki validation
 */
export const LintIssueSchema = z.object({
  type: z.enum(['error', 'warning', 'info']),
  code: z.string(),
  message: z.string(),
  path: z.string(),
  line: z.number().optional(),
  column: z.number().optional(),
});

export type LintIssue = z.infer<typeof LintIssueSchema>;

/**
 * Wiki creation request
 */
export const CreateWikiPageRequestSchema = z.object({
  slug: z.string(),
  title: z.string(),
  content: z.string(),
  tags: z.array(z.string()).optional(),
  type: z.string().optional(),
});

export type CreateWikiPageRequest = z.infer<typeof CreateWikiPageRequestSchema>;

/**
 * Wiki update request
 */
export const UpdateWikiPageRequestSchema = z.object({
  title: z.string().optional(),
  content: z.string().optional(),
  tags: z.array(z.string()).optional(),
  type: z.string().optional(),
});

export type UpdateWikiPageRequest = z.infer<typeof UpdateWikiPageRequestSchema>;
