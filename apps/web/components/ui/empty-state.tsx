/**
 * Empty State Component
 */
export function EmptyState({
  title = 'Nothing here yet',
  description,
  action,
  actionLabel,
  className = '',
}: {
  title?: string;
  description?: string;
  action?: () => void;
  actionLabel?: string;
  className?: string;
}) {
  return (
    <div className={`flex flex-col items-center justify-center py-12 ${className}`}>
      <div className="text-center">
        <p className="text-lg font-medium text-muted-foreground">{title}</p>
        {description && (
          <p className="text-sm text-muted-foreground mt-2">{description}</p>
        )}
        {action && actionLabel && (
          <button
            onClick={action}
            className="mt-4 px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90"
          >
            {actionLabel}
          </button>
        )}
      </div>
    </div>
  );
}