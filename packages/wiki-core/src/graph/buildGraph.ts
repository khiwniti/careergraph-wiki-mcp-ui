// Graph builder - creates graph data from wiki pages
import { WikiPage } from '../parser.js';

export interface GraphNode {
  id: string;
  label: string;
  type: string;
  slug: string;
  tags?: string[];
  confidence?: number;
  provider?: string;
  careerValue?: number;
}

export interface GraphEdge {
  source: string;
  target: string;
  type: string;
  label?: string;
}

export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

/**
 * Build graph from wiki pages
 */
export function buildGraph(pages: WikiPage[]): GraphData {
  const nodes: GraphNode[] = [];
  const edges: GraphEdge[] = [];
  
  for (const page of pages) {
    // Add node for this page
    nodes.push({
      id: page.slug,
      label: page.frontmatter.title || page.slug,
      type: page.frontmatter.type || 'page',
      slug: page.slug,
      tags: page.frontmatter.tags,
      provider: page.frontmatter.provider,
    });
  }
  
  // TODO: Add edge extraction from wikilinks
  // This will be implemented in T057
  
  return { nodes, edges };
}
