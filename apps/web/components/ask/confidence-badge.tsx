/**
 * Confidence Badge Component
 * Displays the confidence level of an answer
 */

interface ConfidenceBadgeProps {
  confidence: number;
}

export function ConfidenceBadge({ confidence }: ConfidenceBadgeProps) {
  const percentage = Math.round(confidence * 100);

  let colorClass = 'bg-gray-100 text-gray-800';
  if (confidence >= 0.8) {
    colorClass = 'bg-green-100 text-green-800';
  } else if (confidence >= 0.5) {
    colorClass = 'bg-yellow-100 text-yellow-800';
  } else if (confidence > 0) {
    colorClass = 'bg-red-100 text-red-800';
  }

  return (
    <span className={`px-2 py-1 rounded text-sm font-medium ${colorClass}`}>
      {percentage}%
    </span>
  );
}
