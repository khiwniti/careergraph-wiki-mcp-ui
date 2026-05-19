/**
 * Ask Page - Ask Anything from Verified Wiki Evidence
 *
 * Features:
 * - Question input
 * - Answer display with citations
 * - Confidence indicator
 * - Save query
 * - Missing evidence disclosure
 */
'use client';

import { useState } from 'react';
import { askQuestion, saveQuery } from '../lib/api/client';
import { AnswerPanel } from '../components/ask/answer-panel';
import { ConfidenceBadge } from '../components/ask/confidence-badge';
import { CitationList } from '../components/ask/citation-list';
import { ErrorState, EmptyState } from '../components/ui';

export default function AskPage() {
  const [question, setQuestion] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [answer, setAnswer] = useState<string>('');
  const [citations, setCitations] = useState([]);
  const [confidence, setConfidence] = useState(0);
  const [missingEvidence, setMissingEvidence] = useState<string[]>([]);
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');

    try {
      const result = await askQuestion({ question });
      setAnswer(result.answer);
      setCitations(result.citations || []);
      setConfidence(result.confidence);
      setMissingEvidence(result.missingEvidence || []);
    } catch (err) {
      setError('Failed to get answer. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSave = async () => {
    try {
      await saveQuery({ question }, { answer, citations, confidence } as any);
    } catch (err) {
      console.error('Failed to save query');
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold mb-6">Ask Anything</h1>

      {/* Question Form */}
      <form onSubmit={handleSubmit} className="mb-8">
        <div className="flex gap-2">
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question about the wiki..."
            className="flex-1 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-primary"
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={isLoading || !question.trim()}
            className="px-6 py-2 bg-primary text-white rounded-lg disabled:opacity-50"
          >
            {isLoading ? 'Searching...' : 'Ask'}
          </button>
        </div>
      </form>

      {/* Error State */}
      {error && (
        <ErrorState
          message={error}
          onRetry={handleSubmit}
          className="mb-6"
        />
      )}

      {/* Answer Section */}
      {(answer || missingEvidence.length > 0) && (
        <div className="space-y-6">
          {/* Confidence Badge */}
          <div className="flex items-center gap-2">
            <span className="text-sm text-muted-foreground">Confidence:</span>
            <ConfidenceBadge confidence={confidence} />
          </div>

          {/* Answer */}
          <AnswerPanel answer={answer} />

          {/* Citations */}
          {citations.length > 0 && (
            <CitationList citations={citations} />
          )}

          {/* Missing Evidence */}
          {missingEvidence.length > 0 && (
            <div className="p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
              <h3 className="font-semibold text-yellow-800 mb-2">
                Missing Evidence
              </h3>
              <ul className="list-disc list-inside text-yellow-700">
                {missingEvidence.map((item, i) => (
                  <li key={i}>{item}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Save Button */}
          <button
            onClick={handleSave}
            className="px-4 py-2 border border-primary text-primary rounded-lg hover:bg-primary hover:text-white"
          >
            Save Query
          </button>
        </div>
      )}

      {/* Empty State */}
      {!answer && !isLoading && !error && (
        <EmptyState
          title="Ask a question to get started"
          description="Answers are based on verified wiki evidence with citations"
          className="py-12"
        />
      )}
    </div>
  );
}