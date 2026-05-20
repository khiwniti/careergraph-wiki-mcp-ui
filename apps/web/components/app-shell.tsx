// App Shell Component
// Main navigation and layout structure

import Link from 'next/link';
import { ReactNode } from 'react';

interface AppShellProps {
  children: ReactNode;
}

export function AppShell({ children }: AppShellProps) {
  return (
    <div className="min-h-screen bg-background">
      {/* Top Navigation */}
      <header className="border-b">
        <div className="container mx-auto px-4 py-4">
          <nav className="flex items-center space-x-6">
            <Link href="/" className="text-lg font-semibold">
              CareerGraph Wiki
            </Link>
            <div className="flex items-center space-x-4 text-sm">
              <Link href="/ask" className="hover:text-primary">
                Ask
              </Link>
              <Link href="/wiki" className="hover:text-primary">
                Wiki
              </Link>
              <Link href="/graph" className="hover:text-primary">
                Graph
              </Link>
              <Link href="/sources" className="hover:text-primary">
                Sources
              </Link>
              <Link href="/career" className="hover:text-primary">
                Career
              </Link>
              <Link href="/settings" className="hover:text-primary">
                Settings
              </Link>
            </div>
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8">
        {children}
      </main>

      {/* Footer */}
      <footer className="border-t mt-auto">
        <div className="container mx-auto px-4 py-4 text-sm text-muted-foreground">
          CareerGraph Wiki MCP UI - Evidence-based career intelligence
        </div>
      </footer>
    </div>
  );
}
