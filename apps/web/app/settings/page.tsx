/**
 * Settings Page - Wiki Root, Provider Status, Index Status, Privacy Policy
 */
'use client';

import { useState, useEffect } from 'react';
import { LoadingState, ErrorState } from '../../components/ui';
import { getSettings } from '../../lib/api/client';

interface WikiRoot {
  path: string;
  exists: boolean;
}

interface ProviderStatus {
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

interface IndexStatus {
  wikiIndex: {
    pageCount: number;
    lastUpdated: string | null;
  };
  searchIndex: {
    documentCount: number;
    lastUpdated: string | null;
  };
}

interface SettingsData {
  wikiRoot: WikiRoot;
  providerStatus: ProviderStatus;
  indexStatus: IndexStatus;
  privacyPolicy: string;
}

export default function SettingsPage() {
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [settings, setSettings] = useState<SettingsData | null>(null);

  const fetchSettings = async () => {
    setIsLoading(true);
    setError('');
    try {
      const data = await getSettings();
      setSettings(data);
    } catch (err) {
      setError('Failed to load settings. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchSettings();
  }, []);

  if (isLoading) {
    return (
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-6">Settings</h1>
        <LoadingState message="Loading settings..." />
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-6">Settings</h1>
        <ErrorState message={error} onRetry={fetchSettings} />
      </div>
    );
  }

  if (!settings) {
    return null;
  }

  return (
    <div className="max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold mb-6">Settings</h1>

      <div className="space-y-6">
        {/* Wiki Root Section */}
        <section className="border rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-4">Wiki Root</h2>
          <div className="space-y-2">
            <div>
              <span className="text-sm text-muted-foreground">Path:</span>
              <p className="font-mono text-sm bg-muted p-2 rounded mt-1">
                {settings.wikiRoot.path}
              </p>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-sm text-muted-foreground">Status:</span>
              <span
                className={`px-2 py-1 rounded text-xs ${
                  settings.wikiRoot.exists
                    ? 'bg-green-100 text-green-800'
                    : 'bg-red-100 text-red-800'
                }`}
              >
                {settings.wikiRoot.exists ? 'Exists' : 'Not Found'}
              </span>
            </div>
          </div>
        </section>

        {/* Provider Status Section */}
        <section className="border rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-4">Provider Status</h2>
          <div className="grid gap-4 md:grid-cols-3">
            {/* GitHub */}
            <div className="p-4 bg-muted/50 rounded-lg">
              <div className="flex items-center justify-between mb-2">
                <span className="font-medium">GitHub</span>
                <span
                  className={`w-2 h-2 rounded-full ${
                    settings.providerStatus.github.connected
                      ? 'bg-green-500'
                      : 'bg-gray-300'
                  }`}
                />
              </div>
              {settings.providerStatus.github.connected ? (
                <p className="text-sm text-muted-foreground">
                  @{settings.providerStatus.github.username}
                </p>
              ) : (
                <p className="text-sm text-muted-foreground">Not connected</p>
              )}
            </div>

            {/* Vercel */}
            <div className="p-4 bg-muted/50 rounded-lg">
              <div className="flex items-center justify-between mb-2">
                <span className="font-medium">Vercel</span>
                <span
                  className={`w-2 h-2 rounded-full ${
                    settings.providerStatus.vercel.connected
                      ? 'bg-green-500'
                      : 'bg-gray-300'
                  }`}
                />
              </div>
              {settings.providerStatus.vercel.connected ? (
                <p className="text-sm text-muted-foreground">
                  {settings.providerStatus.vercel.team || 'Connected'}
                </p>
              ) : (
                <p className="text-sm text-muted-foreground">Not connected</p>
              )}
            </div>

            {/* Cloudflare */}
            <div className="p-4 bg-muted/50 rounded-lg">
              <div className="flex items-center justify-between mb-2">
                <span className="font-medium">Cloudflare</span>
                <span
                  className={`w-2 h-2 rounded-full ${
                    settings.providerStatus.cloudflare.connected
                      ? 'bg-green-500'
                      : 'bg-gray-300'
                  }`}
                />
              </div>
              {settings.providerStatus.cloudflare.connected ? (
                <p className="text-sm text-muted-foreground">
                  {settings.providerStatus.cloudflare.account || 'Connected'}
                </p>
              ) : (
                <p className="text-sm text-muted-foreground">Not connected</p>
              )}
            </div>
          </div>
        </section>

        {/* Index Status Section */}
        <section className="border rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-4">Index Status</h2>
          <div className="grid gap-4 md:grid-cols-2">
            {/* Wiki Index */}
            <div className="p-4 bg-muted/50 rounded-lg">
              <h3 className="font-medium mb-2">Wiki Index</h3>
              <div className="space-y-1">
                <p className="text-2xl font-bold">{settings.indexStatus.wikiIndex.pageCount}</p>
                <p className="text-sm text-muted-foreground">
                  {settings.indexStatus.wikiIndex.pageCount === 1 ? 'page' : 'pages'}
                </p>
                {settings.indexStatus.wikiIndex.lastUpdated && (
                  <p className="text-xs text-muted-foreground">
                    Updated: {new Date(settings.indexStatus.wikiIndex.lastUpdated).toLocaleString()}
                  </p>
                )}
              </div>
            </div>

            {/* Search Index */}
            <div className="p-4 bg-muted/50 rounded-lg">
              <h3 className="font-medium mb-2">Search Index</h3>
              <div className="space-y-1">
                <p className="text-2xl font-bold">{settings.indexStatus.searchIndex.documentCount}</p>
                <p className="text-sm text-muted-foreground">documents indexed</p>
                {settings.indexStatus.searchIndex.lastUpdated && (
                  <p className="text-xs text-muted-foreground">
                    Updated: {new Date(settings.indexStatus.searchIndex.lastUpdated).toLocaleString()}
                  </p>
                )}
              </div>
            </div>
          </div>
        </section>

        {/* Privacy Policy Section */}
        <section className="border rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-4">Privacy Policy</h2>
          <p className="text-sm text-muted-foreground mb-4">
            {settings.privacyPolicy || 'Your data is processed locally and stored securely. We do not share your personal information with third parties.'}
          </p>
          <a
            href="/privacy"
            className="text-sm text-primary hover:underline"
          >
            Read full Privacy Policy
          </a>
        </section>
      </div>
    </div>
  );
}