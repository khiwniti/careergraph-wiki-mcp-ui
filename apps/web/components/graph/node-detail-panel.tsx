/**
 * Node Detail Panel Component
 * Displays details for a selected graph node
 */

interface NodeData {
  id: string;
  title: string;
  type?: string;
  tags?: string[];
  description?: string;
}

interface NodeDetailPanelProps {
  node: NodeData | null;
  onClose: () => void;
  onNavigate?: (slug: string) => void;
}

export function NodeDetailPanel({ node, onClose }: NodeDetailPanelProps) {
  if (!node) return null;

  return (
    <div className="fixed bottom-4 right-4 w-80 p-4 bg-white border rounded-lg shadow-lg">
      <div className="flex justify-between items-start mb-2">
        <h3 className="font-semibold text-lg">{node.title}</h3>
        <button
          onClick={onClose}
          className="text-muted-foreground hover:text-foreground"
        >
          ×
        </button>
      </div>

      {node.type && (
        <p className="text-sm text-muted-foreground mb-2">Type: {node.type}</p>
      )}

      {node.description && (
        <p className="text-sm mb-2">{node.description}</p>
      )}

      {node.tags && node.tags.length > 0 && (
        <div className="flex flex-wrap gap-1 mt-2">
          {node.tags.map((tag, i) => (
            <span
              key={i}
              className="px-2 py-1 text-xs bg-gray-100 rounded"
            >
              {tag}
            </span>
          ))}
        </div>
      )}

      <a
        href={`/wiki/${node.id}`}
        className="mt-4 block text-center px-4 py-2 bg-primary text-white rounded hover:bg-primary/90"
      >
        Open Wiki Page
      </a>
    </div>
  );
}
