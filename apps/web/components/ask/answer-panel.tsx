// Answer Panel Component
export function AnswerPanel({ answer }: { answer: string }) {
  if (!answer) return null;

  return (
    <div className="p-6 bg-card rounded-lg border">
      <div className="prose dark:prose-invert max-w-none">
        <h3 className="text-lg font-semibold mb-3">Answer</h3>
        <div className="whitespace-pre-wrap">{answer}</div>
      </div>
    </div>
  );
}

// Confidence Badge Component
export function ConfidenceBadge({ confidence }: { confidence: number }) {
  const getConfidenceInfo = () => {
    if (confidence >= 0.7) {
      return { label: 'High', color: 'bg-green-100 text-green-800' };
    }
    if (confidence >= 0.4) {
      return { label: 'Medium', color: 'bg-yellow-100 text-yellow-800' };
    }
    return { label: 'Low', color: 'bg-red-100 text-red-800' };
  };

  const { label, color } = getConfidenceInfo();

  return (
    <span className={`px-3 py-1 rounded-full text-sm font-medium ${color}`}>
      {label} ({Math.round(confidence * 100)}%)
    </span>
  );
}

// Citation List Component
export function CitationList({ citations }: { citations: Array<{ path: string; title: string; excerpt: string; confidence: number }> }) {
  if (!citations || citations.length === 0) return null;

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold">Citations</h3>
      {citations.map((citation, i) => (
        <div key={i} className="p-4 bg-muted rounded-lg border">
          <div className="font-medium text-primary mb-1">
            {citation.title}
          </div>
          <div className="text-sm text-muted-foreground mb-2">
            {citation.path}
          </div>
          <p className="text-sm italic">&ldquo;{citation.excerpt}&rdquo;</p>
          <div className="mt-2 text-xs text-muted-foreground">
            Confidence: {Math.round(citation.confidence * 100)}%
          </div>
        </div>
      ))}
    </div>
  );
}
