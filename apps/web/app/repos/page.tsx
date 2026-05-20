/**
 * Repositories Page - Display all synced GitHub repositories
 */
'use client';

import { useState, useEffect } from 'react';

interface Repo {
  slug: string;
  title: string;
  tags?: string[];
  provider?: string;
  status?: string;
}

export default function ReposPage() {
  const [repos, setRepos] = useState<Repo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState('');

  useEffect(() => {
    loadRepos();
  }, []);

  const loadRepos = async () => {
    setLoading(true);
    try {
      const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
      const res = await fetch(`${API_BASE}/wiki/repos`);
      if (!res.ok) throw new Error('Failed to load repositories');
      const data = await res.json();
      setRepos(data);
    } catch (err: any) {
      setError(err.message || 'Failed to load repositories');
    } finally {
      setLoading(false);
    }
  };

  const filteredRepos = repos.filter(repo =>
    repo.title?.toLowerCase().includes(filter.toLowerCase()) ||
    repo.tags?.some(tag => tag.toLowerCase().includes(filter.toLowerCase()))
  );

  if (loading) {
    return (
      <div className="max-w-6xl mx-auto p-8">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-6xl mx-auto p-8">
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-800">{error}</p>
          <button
            onClick={loadRepos}
            className="mt-2 text-sm text-red-600 hover:underline"
          >
            Try again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto p-8">
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-3xl font-bold mb-2">Repositories</h1>
          <p className="text-muted-foreground">
            {repos.length} repositories synced from GitHub
          </p>
        </div>
        <a
          href="/sources"
          className="px-4 py-2 bg-primary text-white rounded hover:bg-primary/90 text-sm"
        >
          Sync Repositories
        </a>
      </div>

      {/* Search */}
      <div className="mb-6">
        <input
          type="text"
          placeholder="Search repositories by name or tag..."
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          className="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary"
        />
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <StatCard label="Total Repos" value={repos.length.toString()} />
        <StatCard
          label="Active"
          value={repos.filter(r => r.status === 'active').length.toString()}
        />
        <StatCard
          label="Archived"
          value={repos.filter(r => r.status === 'archived').length.toString()}
        />
        <StatCard
          label="With Tags"
          value={repos.filter(r => r.tags && r.tags.length > 0).length.toString()}
        />
      </div>

      {/* Repo Grid */}
      {filteredRepos.length === 0 ? (
        <div className="text-center py-12 text-muted-foreground">
          {filter ? 'No repositories match your search' : 'No repositories found'}
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {filteredRepos.map((repo) => (
            <RepoCard key={repo.slug} repo={repo} />
          ))}
        </div>
      )}
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="p-4 bg-card rounded-lg border">
      <div className="text-2xl font-bold">{value}</div>
      <div className="text-sm text-muted-foreground">{label}</div>
    </div>
  );
}

function RepoCard({ repo }: { repo: Repo }) {
  const repoName = repo.slug?.replace('repos/', '');

  return (
    <div className="p-4 border rounded-lg hover:shadow-md transition-shadow">
      <div className="flex justify-between items-start mb-2">
        <h3 className="font-semibold text-lg truncate flex-1">{repo.title}</h3>
        {repo.status === 'archived' && (
          <span className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded">
            Archived
          </span>
        )}
      </div>

      {repo.tags && repo.tags.length > 0 && (
        <div className="flex flex-wrap gap-1 mb-3">
          {repo.tags.slice(0, 5).map((tag, i) => (
            <span
              key={i}
              className="text-xs bg-primary/10 text-primary px-2 py-0.5 rounded"
            >
              {tag}
            </span>
          ))}
        </div>
      )}

      <div className="flex gap-2">
        <a
          href={`https://github.com/khiwniti/${repoName}`}
          target="_blank"
          rel="noopener noreferrer"
          className="flex-1 text-center px-3 py-1.5 text-sm border border-primary text-primary rounded hover:bg-primary hover:text-white transition-colors"
        >
          GitHub
        </a>
        <a
          href={`/wiki/${repo.slug}`}
          className="flex-1 text-center px-3 py-1.5 text-sm bg-primary text-white rounded hover:bg-primary/90 transition-colors"
        >
          Details
        </a>
      </div>
    </div>
  );
}
