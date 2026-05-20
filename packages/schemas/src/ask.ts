import { z } from 'zod';

/**
 * Ask question request
 */
export const AskRequestSchema = z.object({
  question: z.string(),
  context: z.array(z.string()).optional(),
});

export type AskRequest = z.infer<typeof AskRequestSchema>;

/**
 * Citation for an answer
 */
export const CitationSchema = z.object({
  path: z.string(),
  title: z.string(),
  excerpt: z.string(),
  confidence: z.number(),
});

export type Citation = z.infer<typeof CitationSchema>;

/**
 * Ask response with citations
 */
export const AskResponseSchema = z.object({
  answer: z.string(),
  citations: z.array(CitationSchema),
  confidence: z.number(),
  missingEvidence: z.array(z.string()).optional(),
  conflictingEvidence: z.array(z.string()).optional(),
});

export type AskResponse = z.infer<typeof AskResponseSchema>;

/**
 * Saved query
 */
export const SavedQuerySchema = z.object({
  id: z.string(),
  question: z.string(),
  answer: z.string(),
  citations: z.array(CitationSchema),
  createdAt: z.string(),
});

export type SavedQuery = z.infer<typeof SavedQuerySchema>;
