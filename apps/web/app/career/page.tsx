/**
 * Career Dashboard Page
 */
'use client';

import { useState } from 'react';
import { LoadingState, ErrorState, EmptyState } from '../../components/ui';

interface CareerFeature {
  id: string;
  title: string;
  description: string;
  action: string;
}

export default function CareerPage() {
  const [analyzing, setAnalyzing] = useState(false);
  const [analyzed, setAnalyzed] = useState(false);
  const [error, setError] = useState('');

  const features: CareerFeature[] = [
    {
      id: 'skills',
      title: 'Skills Analysis',
      description: 'Analyze your skills from wiki evidence',
      action: 'Analyze Skills',
    },
    {
      id: 'opportunity',
      title: 'Opportunity Match',
      description: 'Match your skills against job descriptions',
      action: 'Match Opportunity',
    },
    {
      id: 'resume',
      title: 'Resume Builder',
      description: 'Generate resume bullets from evidence',
      action: 'Generate Resume',
    },
  ];

  const handleAnalyze = async () => {
    setAnalyzing(true);
    setError('');

    try {
      // TODO: Implement actual analysis
      await new Promise(resolve => setTimeout(resolve, 1500));
      setAnalyzing(false);
      setAnalyzed(true);
    } catch (err) {
      setError('Failed to analyze skills. Please try again.');
      setAnalyzing(false);
    }
  };

  if (features.length === 0) {
    return (
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-6">Career Intelligence</h1>
        <EmptyState
          title="No career features available"
          description="Connect your sources to unlock career intelligence"
          actionLabel="Add Source"
          action={() => {}}
        />
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold mb-6">Career Intelligence</h1>

      {error && (
        <ErrorState message={error} onRetry={handleAnalyze} className="mb-6" />
      )}

      {analyzing && (
        <LoadingState message="Analyzing your skills..." className="mb-6" />
      )}

      <div className="grid gap-6 md:grid-cols-2">
        {/* Skills Analysis */}
        <div className="p-6 border rounded-lg">
          <h2 className="text-xl font-semibold mb-2">{features[0].title}</h2>
          <p className="text-muted-foreground mb-4">
            {features[0].description}
          </p>
          <button
            onClick={handleAnalyze}
            disabled={analyzing}
            className="px-4 py-2 bg-primary text-white rounded disabled:opacity-50"
          >
            {analyzing ? 'Analyzing...' : features[0].action}
          </button>
        </div>

        {/* Opportunity Match */}
        <div className="p-6 border rounded-lg">
          <h2 className="text-xl font-semibold mb-2">{features[1].title}</h2>
          <p className="text-muted-foreground mb-4">
            {features[1].description}
          </p>
          <button className="px-4 py-2 bg-primary text-white rounded">
            {features[1].action}
          </button>
        </div>

        {/* Resume Generator */}
        <div className="p-6 border rounded-lg">
          <h2 className="text-xl font-semibold mb-2">{features[2].title}</h2>
          <p className="text-muted-foreground mb-4">
            {features[2].description}
          </p>
          <button className="px-4 py-2 bg-primary text-white rounded">
            {features[2].action}
          </button>
        </div>
      </div>
    </div>
  );
}