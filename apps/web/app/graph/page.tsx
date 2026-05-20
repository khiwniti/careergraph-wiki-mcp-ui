/**
 * Graph Page - Visual Knowledge Graph Explorer
 *
 * Features:
 * - Sigma.js graph visualization
 * - Filter by type, tag, provider
 * - Click node to open wiki page
 * - Performance optimized for 500+ nodes
 */
// Force dynamic rendering - Sigma.js requires WebGL which is not available at build time
'use client';

export const dynamic = 'force-dynamic';
export const runtime = 'edge';

import { useState, useEffect } from 'react';
import { getGraph } from '../../lib/api/client';
import { GraphFilters } from '../../components/graph/graph-filters';
import { NodeDetailPanel } from '../../components/graph/node-detail-panel';
import { LoadingState, ErrorState, EmptyState } from '../../components/ui';

// Dynamic import with ssr: false to avoid WebGL issues during build
import nextDynamic from 'next/dynamic';

const GraphCanvas = nextDynamic(() => import('../../components/graph/graph-canvas').then(mod => mod.GraphCanvas), {
  ssr: false,
  loading: () => (
    <div className="flex items-center justify-center h-full">
      <div className="text-muted-foreground">Loading graph visualization...</div>
    </div>
  ),
});

export default function GraphPage() {
  const [graphData, setGraphData] = useState<{ nodes: any[]; edges: any[] }>({ nodes: [], edges: [] });
  const [isLoading, setIsLoading] = useState(true);
  const [selectedNode, setSelectedNode] = useState<any>(null);
  const [filters, setFilters] = useState({
    types: [],
    tags: [],
    providers: [],
  });
  const [error, setError] = useState('');

  useEffect(() => {
    loadGraph();
  }, []);

  const loadGraph = async () => {
    setIsLoading(true);
    setError('');

    try {
      const data = await getGraph();
      setGraphData(data);
    } catch (err) {
      setError('Failed to load graph. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleNodeClick = (node: any) => {
    setSelectedNode(node);
  };

  const handleNodeDoubleClick = (node: any) => {
    // Navigate to wiki page
    if (node.slug) {
      window.location.href = `/wiki/${node.slug}`;
    }
  };

  const handleFilterChange = (newFilters: typeof filters) => {
    setFilters(newFilters);
    // Re-fetch or filter locally
    loadGraph();
  };

  return (
    <div className="h-[calc(100vh-4rem)] flex flex-col">
      <div className="flex items-center justify-between p-4 border-b">
        <h1 className="text-2xl font-bold">Knowledge Graph</h1>
        <GraphFilters
          filters={filters}
          onChange={handleFilterChange}
          onReset={() => setFilters({ types: [], tags: [], providers: [] })}
        />
      </div>

      <div className="flex-1 flex overflow-hidden">
        {/* Graph Canvas */}
        <div className="flex-1 relative">
          {isLoading && (
            <div className="absolute inset-0 flex items-center justify-center bg-background/80 z-10">
              <LoadingState message="Loading graph..." />
            </div>
          )}

          {error && (
            <div className="absolute inset-0 flex items-center justify-center">
              <ErrorState message={error} onRetry={loadGraph} />
            </div>
          )}

          {!isLoading && !error && graphData.nodes.length === 0 && (
            <div className="absolute inset-0 flex items-center justify-center">
              <EmptyState
                title="No nodes in graph"
                description="Create wiki pages to build the graph"
              />
            </div>
          )}

          <GraphCanvas
            data={graphData}
            onNodeClick={handleNodeClick}
            onNodeDoubleClick={handleNodeDoubleClick}
          />
        </div>

        {/* Node Detail Panel */}
        {selectedNode && (
          <NodeDetailPanel
            node={selectedNode}
            onClose={() => setSelectedNode(null)}
            onNavigate={(slug) => {
              window.location.href = `/wiki/${slug}`;
            }}
          />
        )}
      </div>
    </div>
  );
}
