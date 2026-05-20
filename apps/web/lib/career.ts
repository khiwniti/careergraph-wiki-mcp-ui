/**
 * Career Intelligence Router
 * 
 * Endpoints:
 * - POST /skills - Analyze skills
 * - POST /opportunity-match - Match opportunity
 * - POST /resume - Generate resume
 */
import { askQuestion } from '../lib/api/client';

export async function analyzeSkills() {
  // Use ask workflow for career analysis
  return askQuestion({ question: 'Analyze my skills from the wiki' });
}

export async function matchOpportunity(description: string) {
  return askQuestion({ 
    question: `Match my skills against: ${description}` 
  });
}

export async function generateResume() {
  return askQuestion({ question: 'Generate resume bullets from my experience' });
}
