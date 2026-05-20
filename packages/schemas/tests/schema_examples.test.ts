/**
 * Schema contract tests - verify TypeScript schemas match Python models
 * 
 * These tests ensure that the TypeScript Zod schemas and Python Pydantic models
 * produce compatible JSON structures for API communication.
 */

import { describe, it, expect } from 'vitest';
import { WikiPageSchema } from '../src/wiki.js';
import { GraphDataSchema } from '../src/graph.js';
import { SyncRunSchema } from '../src/sync.js';
import { AskResponseSchema } from '../src/ask.js';
import { CareerSummarySchema } from '../src/career.js';

describe('Schema Contract Tests', () => {
  describe('WikiPage', () => {
    it('should validate a complete wiki page', () => {
      const data = {
        slug: 'projects/my-project',
        title: 'My Project',
        content: '# My Project\n\nDescription here.',
        frontmatter: {
          title: 'My Project',
          created: '2024-01-01T00:00:00Z',
          updated: '2024-01-02T00:00:00Z',
          tags: ['project', 'typescript'],
          type: 'project',
        },
        path: '/wiki/projects/my-project.md',
      };

      const result = WikiPageSchema.safeParse(data);
      expect(result.success).toBe(true);
    });

    it('should validate with minimal fields', () => {
      const data = {
        slug: 'test',
        title: 'Test',
        content: 'Content',
        frontmatter: {
          title: 'Test',
        },
        path: '/wiki/test.md',
      };

      const result = WikiPageSchema.safeParse(data);
      expect(result.success).toBe(true);
    });
  });

  describe('GraphData', () => {
    it('should validate graph with nodes and edges', () => {
      const data = {
        nodes: [
          {
            id: 'react',
            label: 'React',
            type: 'skill',
            slug: 'skills/react',
            tags: ['frontend', 'javascript'],
          },
          {
            id: 'typescript',
            label: 'TypeScript',
            type: 'skill',
            slug: 'skills/typescript',
          },
        ],
        edges: [
          {
            source: 'react',
            target: 'typescript',
            type: 'uses',
          },
        ],
      };

      const result = GraphDataSchema.safeParse(data);
      expect(result.success).toBe(true);
    });

    it('should validate empty graph', () => {
      const data = { nodes: [], edges: [] };
      const result = GraphDataSchema.safeParse(data);
      expect(result.success).toBe(true);
    });
  });

  describe('SyncRun', () => {
    it('should validate sync run', () => {
      const data = {
        id: 'sync-123',
        provider: 'github',
        status: 'completed',
        startedAt: '2024-01-01T00:00:00Z',
        completedAt: '2024-01-01T00:01:00Z',
        changesDetected: 5,
        changesApplied: 3,
      };

      const result = SyncRunSchema.safeParse(data);
      expect(result.success).toBe(true);
    });
  });

  describe('AskResponse', () => {
    it('should validate answer with citations', () => {
      const data = {
        answer: 'Based on the wiki...',
        citations: [
          {
            path: '/wiki/projects/api.md',
            title: 'API Project',
            excerpt: 'The API was built with FastAPI...',
            confidence: 0.95,
          },
        ],
        confidence: 0.9,
      };

      const result = AskResponseSchema.safeParse(data);
      expect(result.success).toBe(true);
    });

    it('should validate with missing evidence', () => {
      const data = {
        answer: 'I cannot find evidence for...',
        citations: [],
        confidence: 0.3,
        missingEvidence: ['Specific claim about X'],
      };

      const result = AskResponseSchema.safeParse(data);
      expect(result.success).toBe(true);
    });
  });

  describe('CareerSummary', () => {
    it('should validate career summary', () => {
      const data = {
        skills: [
          {
            skill: 'TypeScript',
            strength: 0.9,
            evidence: ['/wiki/projects/api.md'],
            gaps: ['Advanced types'],
          },
        ],
        experience: [
          {
            title: 'Senior Engineer',
            evidence: ['/wiki/career/experience.md'],
          },
        ],
        recommendations: ['Consider learning Rust'],
      };

      const result = CareerSummarySchema.safeParse(data);
      expect(result.success).toBe(true);
    });
  });
});
