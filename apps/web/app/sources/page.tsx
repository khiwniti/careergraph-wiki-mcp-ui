/**
 * Source Sync Center Page
 *
 * Main hub for managing source syncs
 */
'use client';

import { useState } from 'react';
import { LoadingState, ErrorState, EmptyState } from '../components/ui';

export default function SourcesPage() {
  const [syncing, setSyncing] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [sources, setSources] = useState<Array<{ id: string; name: string; description: string; connected: boolean }>>([
    { id: 'github', name: 'GitHub', description: 'Sync repositories, READMEs, and metadata', connected: false },
    { id: 'vercel', name: 'Vercel', description: 'Sync projects and deployments', connected: false },
    { id: 'cloudflare', name: 'Cloudflare', description: 'Sync zones, DNS, and Workers', connected: false },
  ]);

  const handleSync = async (provider: string) => {
    setSyncing(provider);
    setError(null);

    try {
      // TODO: Implement actual sync
      await new Promise(resolve => setTimeout(resolve, 1500));
      setSyncing(null);
    } catch (err) {
      setError(`Failed to sync ${provider}`);
      setSyncing(null);
    }
  };

  const handleConnect = (provider: string) => {
    // TODO: Implement OAuth connection
    console.log('Connect to', provider);
  };

  if (sources.length === 0) {
    return (
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-6">Source Sync Center</h1>
        <EmptyState
          title="No sources configured"
          description="Connect a source to start syncing data"
          actionLabel="Add Source"
          action={() => {}}
        />
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold mb-6">Source Sync Center</h1>

      {error && (
        <ErrorState message={error} onRetry={() => handleSync(syncing || '')} className="mb-6" />
      )}

      <div className="grid gap-6 md:grid-cols-3">
        {/* GitHub */}
        <SourceCard
          name="GitHub"
          description="Sync repositories, READMEs, and metadata"
          onSync={() => handleSync('github')}
          onConnect={() => handleConnect('github')}
          syncing={syncing === 'github'}
          connected={sources.find(s => s.id === 'github')?.connected ?? false}
        />

        {/* Vercel */}
        <SourceCard
          name="Vercel"
          description="Sync projects and deployments"
          onSync={() => handleSync('vercel')}
          onConnect={() => handleConnect('vercel')}
          syncing={syncing === 'vercel'}
          connected={sources.find(s => s.id === 'vercel')?.connected ?? false}
        />

        {/* Cloudflare */}
        <SourceCard
          name="Cloudflare"
          description="Sync zones, DNS, and Workers"
          onSync={() => handleSync('cloudflare')}
          onConnect={() => handleConnect('cloudflare')}
          syncing={syncing === 'cloudflare'}
          connected={sources.find(s => s.id === 'cloudflare')?.connected ?? false}
        />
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
}: {
  name: string;
  description: string;
  onSync: () => void;
  onConnect: () => void;
  syncing: boolean;
  connected: boolean;
}) {
  return (
    <div className="p-6 border rounded-lg">
      <h2 className="text-xl font-semibold mb-2">{name}</h2>
      <p className="text-muted-foreground mb-4">{description}</p>
      {connected ? (
        <button
          onClick={onSync}
          disabled={syncing}
          className="w-full px-4 py-2 bg-primary text-white rounded disabled:opacity-50"
        >
          {syncing ? <LoadingState message="Syncing..." /> : 'Sync Now'}
        </button>
      ) : (
        <button
          onClick={onConnect}
          className="w-full px-4 py-2 border border-primary text-primary rounded hover:bg-primary hover:text-white"
        >
          Connect
        </button>
      )}
    </div>
  );
}