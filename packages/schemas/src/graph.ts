import { z } from 'zod';

/**
 * Graph node - represents a wiki page or entity in the knowledge graph
 */
export const GraphNodeSchema = z.object({
  id: z.string(),
  label: z.string(),
  type: z.string(),
  slug: z.string(),
  tags: z.array(z.string()).optional(),
  confidence: z.number().optional(),
  provider: z.string().optional(),
  careerValue: z.number().optional(),
});

export type GraphNode = z.infer<typeof GraphNodeSchema>;

/**
 * Graph edge - represents a relationship between nodes
 */
export const GraphEdgeSchema = z.object({
  source: z.string(),
  target: z.string(),
  type: z.string(),
  label: z.string().optional(),
});

export type GraphEdge = z.infer<typeof GraphEdgeSchema>;

/**
 * Complete graph data structure
 */
export const GraphDataSchema = z.object({
  nodes: z.array(GraphNodeSchema),
  edges: z.array(GraphEdgeSchema),
});

export type GraphData = z.infer<typeof GraphDataSchema>;

/**
 * Graph filter options
 */
export const GraphFilterSchema = z.object({
  types: z.array(z.string()).optional(),
  tags: z.array(z.string()).optional(),
  providers: z.array(z.string()).optional(),
  minConfidence: z.number().optional(),
  minCareerValue: z.number().optional(),
});

export type GraphFilter = z.infer<typeof GraphFilterSchema>;
