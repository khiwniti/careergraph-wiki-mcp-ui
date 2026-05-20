// API Client for CareerGraph Wiki
// Provides typed access to backend API endpoints

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// Types
export interface WikiPage {
  slug: string;
  title: string;
  content: string;
  frontmatter: {
    title: string;
    tags?: string[];
    type?: string;
  };
  path: string;
}

export interface CreatePageRequest {
  slug: string;
  title: string;
  content: string;
  tags?: string[];
  type?: string;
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
}

export interface GraphData {
  nodes: Array<{
    id: string;
    label: string;
    type: string;
    slug: string;
    tags?: string[];
  }>;
  edges: Array<{
    source: string;
    target: string;
    type: string;
    label?: string;
  }>;
}

// Wiki API
export async function listPages(): Promise<WikiPage[]> {
  const res = await fetch(`${API_BASE}/wiki/pages`);
  if (!res.ok) throw new Error('Failed to list pages');
  return res.json();
}

export async function getPage(slug: string): Promise<WikiPage> {
  const res = await fetch(`${API_BASE}/wiki/pages/${encodeURIComponent(slug)}`);
  if (!res.ok) throw new Error('Failed to get page');
  return res.json();
}

export async function createPage(data: CreatePageRequest): Promise<WikiPage> {
  const res = await fetch(`${API_BASE}/wiki/pages`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error('Failed to create page');
  return res.json();
}

export async function updatePage(slug: string, data: Partial<CreatePageRequest>): Promise<WikiPage> {
  const res = await fetch(`${API_BASE}/wiki/pages/${encodeURIComponent(slug)}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error('Failed to update page');
  return res.json();
}

export async function deletePage(slug: string): Promise<void> {
  const res = await fetch(`${API_BASE}/wiki/pages/${encodeURIComponent(slug)}`, {
    method: 'DELETE',
  });
  if (!res.ok) throw new Error('Failed to delete page');
}

// Ask API
export async function askQuestion(data: AskRequest): Promise<AskResponse> {
  const res = await fetch(`${API_BASE}/ask/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error('Failed to ask question');
  return res.json();
}

// Graph API
export async function getGraph(): Promise<GraphData> {
  const res = await fetch(`${API_BASE}/wiki/graph`);
  if (!res.ok) throw new Error('Failed to get graph');
  return res.json();
}

// Health check
export async function healthCheck(): Promise<{ status: string; version: string }> {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error('Health check failed');
  return res.json();
}

// Settings API
export interface WikiRoot {
  path: string;
  exists: boolean;
}

export interface ProviderStatus {
  github: {
    connected: boolean;
    username?: string;
  };
  vercel: {
    connected: boolean;
    team?: string;
  };
  cloudflare: {
    connected: boolean;
    account?: string;
  };
}

export interface IndexStatus {
  wikiIndex: {
    pageCount: number;
    lastUpdated: string | null;
  };
  searchIndex: {
    documentCount: number;
    lastUpdated: string | null;
  };
}

export interface SettingsData {
  wikiRoot: WikiRoot;
  providerStatus: ProviderStatus;
  indexStatus: IndexStatus;
  privacyPolicy: string;
}

export async function getSettings(): Promise<SettingsData> {
  const res = await fetch(`${API_BASE}/settings`);
  if (!res.ok) throw new Error('Failed to get settings');
  return res.json();
}

// Source sync API
export interface SyncResult {
  success: boolean;
  repos_synced?: number;
  repos_skipped?: number;
  total?: number;
  error?: string;
}

export async function syncGitHub(): Promise<SyncResult> {
  const res = await fetch(`${API_BASE}/wiki/sync/github`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error('Failed to sync GitHub');
  return res.json();
}

export async function syncVercel(): Promise<SyncResult> {
  const res = await fetch(`${API_BASE}/wiki/sync/vercel`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error('Failed to sync Vercel');
  return res.json();
}

export async function syncCloudflare(): Promise<SyncResult> {
  const res = await fetch(`${API_BASE}/wiki/sync/cloudflare`, {
    method: 'POST',
  });
  if (!res.ok) throw new Error('Failed to sync Cloudflare');
  return res.json();
}

export async function saveQuery(
  request: { question: string },
  response: { answer: string; citations?: any[]; confidence?: number }
): Promise<void> {
  // TODO: Implement query saving to database
  // For now, just log it
  console.log('Saving query:', request.question, response);
}
