// Schema exports - re-export from @careergraph/schemas when available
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

export interface AskRequest {
  question: string;
  context?: string[];
}

export interface AskResponse {
  answer: string;
  citations: Array<{
    path: string;
    title: string;
    excerpt: string;
    confidence: number;
  }>;
  confidence: number;
  missingEvidence?: string[];
  conflictingEvidence?: string[];
}
