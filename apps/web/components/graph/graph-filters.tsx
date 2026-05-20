/**
 * Graph Filters Component
 * 
 * Filter graph by type, tag, provider, confidence
 */
'use client';

interface GraphFiltersProps {
  filters: {
    types: string[];
    tags: string[];
    providers: string[];
  };
  onChange: (filters: any) => void;
  onReset: () => void;
}

export function GraphFilters({ filters, onChange, onReset }: GraphFiltersProps) {
  return (
    <div className="flex items-center gap-4">
      {/* Type Filter */}
      <select
        className="px-3 py-2 border rounded-md text-sm"
        value={filters.types[0] || ''}
        onChange={(e) => onChange({ ...filters, types: e.target.value ? [e.target.value] : [] })}
      >
        <option value="">All Types</option>
        <option value="project">Projects</option>
        <option value="skill">Skills</option>
        <option value="career">Career</option>
        <option value="entity">Entities</option>
      </select>

      {/* Reset Button */}
      <button
        onClick={onReset}
        className="px-3 py-2 text-sm text-primary hover:bg-primary/10 rounded-md"
      >
        Reset Filters
      </button>
    </div>
  );
}

/**
 * Node Detail Panel Component
 * 
 * Shows details for selected node
 */
interface NodeDetailPanelProps {
  node: any;
  onClose: () => void;
  onNavigate: (slug: string) => void;
}

export function NodeDetailPanel({ node, onClose, onNavigate }: NodeDetailPanelProps) {
  if (!node) return null;

  return (
    <div className="w-80 border-l bg-card p-4 overflow-y-auto">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold">{node.label}</h2>
        <button onClick={onClose} className="text-muted-foreground hover:text-foreground">
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      <div className="space-y-4">
        {/* Type Badge */}
        <div className="flex items-center gap-2">
          <span className="text-sm text-muted-foreground">Type:</span>
          <span className="px-2 py-1 bg-primary/10 text-primary text-xs rounded-full">
            {node.type || 'page'}
          </span>
        </div>

        {/* Tags */}
        {node.tags && node.tags.length > 0 && (
          <div>
            <h3 className="text-sm font-medium mb-2">Tags</h3>
            <div className="flex flex-wrap gap-2">
              {node.tags.map((tag: string, i: number) => (
                <span key={i} className="px-2 py-1 bg-muted text-xs rounded">
                  {tag}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Provider */}
        {node.provider && (
          <div>
            <h3 className="text-sm font-medium mb-2">Provider</h3>
            <p className="text-sm text-muted-foreground">{node.provider}</p>
          </div>
        )}

        {/* Actions */}
        <div className="pt-4 border-t flex gap-2">
          <button
            onClick={() => onNavigate(node.slug)}
            className="flex-1 px-3 py-2 bg-primary text-white text-sm rounded-md hover:bg-primary/90"
          >
            Open Page
          </button>
        </div>
      </div>
    </div>
  );
}

/**
 * Graph Empty State Component
 */
export function GraphEmptyState({ onInitialize }: { onInitialize: () => void }) {
  return (
    <div className="flex flex-col items-center justify-center h-full text-center p-8">
      <svg
        className="w-16 h-16 text-muted-foreground mb-4"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={1.5}
          d="M19.428 15.428a2 2 0 00-1.022-.547l-2.384-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-5.338 0l-.318-.158a6 6 0 00-3.86-.517l-2.384.477a2 2 0 00-1.022.547M10 10a2 2 0 100-4 2 2 0 000 4z"
        />
      </svg>
      <h3 className="text-lg font-semibold mb-2">No Graph Data</h3>
      <p className="text-muted-foreground mb-4 max-w-md">
        Create wiki pages with links to build a knowledge graph
      </p>
      <button
        onClick={onInitialize}
        className="px-4 py-2 bg-primary text-white rounded-md hover:bg-primary/90"
      >
        Initialize Wiki
      </button>
    </div>
  );
}
