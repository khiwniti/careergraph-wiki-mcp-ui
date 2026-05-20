/**
 * Source Sync Center Page
 *
 * Main hub for managing source syncs - GitHub, Vercel, Cloudflare
 */
'use client';

import { useState, useEffect } from 'react';
import { LoadingState, ErrorState } from '../../components/ui';
import { syncGitHub, syncVercel, syncCloudflare, listPages } from '../../lib/api/client';

interface SyncResult {
  repos_synced?: number;
  projects_synced?: number;
  zones_synced?: number;
  workers_synced?: number;
  total?: number;
  error?: string;
  success: boolean;
}

interface SourceItem {
  id: string;
  name: string;
  description: string;
  connected: boolean;
  itemCount: number;
  type: 'github' | 'vercel' | 'cloudflare';
}

export default function SourcesPage() {
  const [syncing, setSyncing] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [syncResult, setSyncResult] = useState<SyncResult | null>(null);
  const [sources, setSources] = useState<SourceItem[]>([
    { id: 'github', name: 'GitHub', description: 'Sync repositories, READMEs, and metadata', connected: true, itemCount: 0, type: 'github' },
    { id: 'vercel', name: 'Vercel', description: 'Sync projects and deployments', connected: true, itemCount: 0, type: 'vercel' },
    { id: 'cloudflare', name: 'Cloudflare', description: 'Sync zones, DNS, and Workers', connected: true, itemCount: 0, type: 'cloudflare' },
  ]);

  useEffect(() => {
    loadItemCounts();
  }, []);

  const loadItemCounts = async () => {
    try {
      const pages = await listPages();
      const githubRepos = pages.filter(p => p.slug?.startsWith('repos/')).length;
      const vercelProjects = pages.filter(p => p.slug?.startsWith('vercel/')).length;
      const cloudflareZones = pages.filter(p => p.slug?.startsWith('cloudflare/')).length;

      setSources(prev => prev.map(source => {
        if (source.type === 'github') return { ...source, itemCount: githubRepos };
        if (source.type === 'vercel') return { ...source, itemCount: vercelProjects };
        if (source.type === 'cloudflare') return { ...source, itemCount: cloudflareZones };
        return source;
      }));
    } catch {
      console.error('Failed to load item counts');
    }
  };

  const handleSync = async (provider: string) => {
    setSyncing(provider);
    setError(null);

    try {
      let result: SyncResult;

      if (provider === 'github') {
        result = await syncGitHub();
      } else if (provider === 'vercel') {
        result = await syncVercel();
      } else if (provider === 'cloudflare') {
        result = await syncCloudflare();
      } else {
        throw new Error(`Unknown provider: ${provider}`);
      }

      if (result.success) {
        setSyncResult(result);
        setError(null);
        await loadItemCounts();
      } else {
        setError(result.error || 'Sync failed');
      }
      setSyncing(null);
    } catch (err: any) {
      setError(err.message || `Failed to sync ${provider}`);
      setSyncing(null);
    }
  };

  const handleConnect = (provider: string) => {
    console.log('Connect to', provider);
  };

  return (
    <div className="max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold mb-6">Source Sync Center</h1>

      {error && (
        <ErrorState message={error} onRetry={() => handleSync(syncing || '')} className="mb-6" />
      )}

      {syncResult && (
        <div className="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg">
          <p className="text-green-800 font-medium">Sync completed!</p>
          <p className="text-green-700 text-sm mt-1">
            {syncResult.repos_synced !== undefined && `GitHub: ${syncResult.repos_synced} repos`}
            {syncResult.projects_synced !== undefined && `Vercel: ${syncResult.projects_synced} projects`}
            {syncResult.zones_synced !== undefined && `Cloudflare: ${syncResult.zones_synced} zones, ${syncResult.workers_synced || 0} workers`}
          </p>
        </div>
      )}

      <div className="grid gap-6 md:grid-cols-3">
        {sources.map((source) => (
          <SourceCard
            key={source.id}
            name={source.name}
            description={source.description}
            onSync={() => handleSync(source.id)}
            onConnect={() => handleConnect(source.id)}
            syncing={syncing === source.id}
            connected={source.connected}
            itemCount={source.itemCount}
            type={source.type}
          />
        ))}
      </div>
    </div>
  );
}

function SourceCard({
  name,
  description,
  onSync,
  onConnect,
  syncing,
  connected,
  itemCount,
  type,
}: {
  name: string;
  description: string;
  onSync: () => void;
  onConnect: () => void;
  syncing: boolean;
  connected: boolean;
  itemCount: number;
  type: string;
}) {
  const getViewPath = () => {
    if (type === 'github') return '/repos';
    if (type === 'vercel') return '/graph?filter=type:vercel_project';
    if (type === 'cloudflare') return '/graph?filter=type:cloudflare_zone';
    return '/graph';
  };

  const getViewLabel = () => {
    if (type === 'github') return 'View Repositories';
    if (type === 'vercel') return 'View Projects';
    if (type === 'cloudflare') return 'View Resources';
    return 'View';
  };

  return (
    <div className="p-6 border rounded-lg">
      <div className="flex justify-between items-start mb-2">
        <h2 className="text-xl font-semibold">{name}</h2>
        {itemCount > 0 && (
          <span className="text-xs bg-primary/10 text-primary px-2 py-1 rounded-full">
            {itemCount} items
          </span>
        )}
      </div>
      <p className="text-muted-foreground mb-4 text-sm">{description}</p>
      {connected ? (
        <div className="space-y-2">
          <a
            href={getViewPath()}
            className="block w-full px-4 py-2 text-center text-sm border border-primary text-primary rounded hover:bg-primary hover:text-white transition-colors"
          >
            {getViewLabel()}
          </a>
          <button
            onClick={onSync}
            disabled={syncing}
            className="w-full px-4 py-2 bg-primary text-white rounded disabled:opacity-50 disabled:cursor-not-allowed text-sm"
          >
            {syncing ? <LoadingState message="Syncing..." /> : 'Sync Now'}
          </button>
        </div>
      ) : (
        <button
          onClick={onConnect}
          className="w-full px-4 py-2 border border-primary text-primary rounded hover:bg-primary hover:text-white text-sm"
        >
          Connect
        </button>
      )}
    </div>
  );
}
