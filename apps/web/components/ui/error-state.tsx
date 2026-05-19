/**
 * Error State Component
 */
export function ErrorState({
  message = 'Something went wrong',
  onRetry,
  className = '',
}: {
  message?: string;
  onRetry?: () => void;
  className?: string;
}) {
  return (
    <div className={`flex flex-col items-center justify-center py-12 ${className}`}>
      <div className="p-4 bg-red-50 border border-red-200 rounded-lg text-red-800 max-w-md">
        <p className="font-medium mb-2">Error</p>
        <p className="text-sm">{message}</p>
        {onRetry && (
          <button
            onClick={onRetry}
            className="mt-4 px-4 py-2 bg-red-100 hover:bg-red-200 rounded text-sm font-medium"
          >
            Try Again
          </button>
        )}
      </div>
    </div>
  );
}