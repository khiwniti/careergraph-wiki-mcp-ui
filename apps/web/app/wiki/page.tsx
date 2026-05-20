/**
 * Wiki Management Page
 * 
 * Features:
 * - View all wiki pages
 * - Create new pages
 * - Edit existing pages
 * - Delete pages
 */
'use client';

import { useState } from 'react';
import { EmptyState } from '../../components/ui';

export default function WikiPage() {
  const [pages, setPages] = useState<Array<{ path: string; title: string }>>([]);
  const [isLoading, setIsLoading] = useState(false);

  return (
    <main className="min-h-screen p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-4xl font-bold mb-2">Wiki Management</h1>
        <p className="text-muted-foreground mb-8">
          Create and manage your wiki pages
        </p>

        <div className="grid gap-4">
          {pages.length === 0 ? (
            <EmptyState
              title="No wiki pages yet"
              description="Create your first wiki page to get started"
              actionLabel="Create Page"
              action={() => {}}
            />
          ) : (
            pages.map((page) => (
              <div key={page.path} className="p-4 border rounded-lg">
                <h3 className="text-lg font-semibold">{page.title}</h3>
                <p className="text-sm text-muted-foreground">{page.path}</p>
              </div>
            ))
          )}
        </div>
      </div>
    </main>
  );
}
