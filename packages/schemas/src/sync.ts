import { z } from 'zod';

/**
 * Sync run status and metadata
 */
export const SyncRunSchema = z.object({
  id: z.string(),
  provider: z.string(),
  status: z.enum(['pending', 'running', 'completed', 'failed']),
  startedAt: z.string(),
  completedAt: z.string().optional(),
  error: z.string().optional(),
  changesDetected: z.number(),
  changesApplied: z.number().optional(),
});

export type SyncRun = z.infer<typeof SyncRunSchema>;

/**
 * Proposed change from a sync operation
 */
export const ProposedChangeSchema = z.object({
  id: z.string(),
  type: z.enum(['create', 'update', 'delete']),
  path: z.string(),
  content: z.string().optional(),
  previousContent: z.string().optional(),
  redactionWarnings: z.array(z.string()).optional(),
});

export type ProposedChange = z.infer<typeof ProposedChangeSchema>;

/**
 * Source provider configuration
 */
export const SourceProviderSchema = z.object({
  name: z.string(),
  enabled: z.boolean(),
  lastSyncAt: z.string().optional(),
  status: z.enum(['ok', 'error', 'pending']).optional(),
});

export type SourceProvider = z.infer<typeof SourceProviderSchema>;
