import Link from 'next/link';
import { EmptyState } from '../components/ui';

const navigation = [
  {
    href: '/ask',
    title: 'Ask Anything',
    description: 'Get answers from verified wiki evidence',
    icon: '?',
  },
  {
    href: '/wiki',
    title: 'Wiki Management',
    description: 'Create and manage wiki pages',
    icon: 'W',
  },
  {
    href: '/graph',
    title: 'Graph Viewer',
    description: 'Explore knowledge graph',
    icon: 'G',
  },
  {
    href: '/repos',
    title: 'Repositories',
    description: 'View synced GitHub repositories',
    icon: 'R',
  },
  {
    href: '/sources',
    title: 'Source Sync',
    description: 'Connect your data sources',
    icon: 'S',
  },
  {
    href: '/career',
    title: 'Career Intelligence',
    description: 'Analyze your career data',
    icon: 'C',
  },
];

export default function Home() {
  if (navigation.length === 0) {
    return (
      <main className="min-h-screen p-8">
        <EmptyState
          title="Welcome to CareerGraph Wiki"
          description="Get started by setting up your first source"
          actionLabel="Add Source"
          action={() => {}}
        />
      </main>
    );
  }

  return (
    <main className="min-h-screen p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-4xl font-bold mb-2">CareerGraph Wiki MCP UI</h1>
        <p className="text-muted-foreground mb-8">
          Your personal career knowledge graph powered by MCP
        </p>

        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {navigation.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className="p-6 border rounded-lg hover:border-primary hover:shadow-md transition-colors"
            >
              <div className="text-3xl font-bold mb-2">{item.icon}</div>
              <h2 className="text-xl font-semibold mb-1">{item.title}</h2>
              <p className="text-sm text-muted-foreground">
                {item.description}
              </p>
            </Link>
          ))}
        </div>
      </div>
    </main>
  );
}