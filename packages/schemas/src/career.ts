import { z } from 'zod';

/**
 * Skill analysis result
 */
export const SkillAnalysisSchema = z.object({
  skill: z.string(),
  strength: z.number(),
  evidence: z.array(z.string()),
  gaps: z.array(z.string()),
});

export type SkillAnalysis = z.infer<typeof SkillAnalysisSchema>;

/**
 * Opportunity match result
 */
export const OpportunityMatchSchema = z.object({
  opportunity: z.object({
    title: z.string(),
    description: z.string(),
    requirements: z.array(z.string()),
  }),
  matches: z.array(
    z.object({
      requirement: z.string(),
      evidence: z.array(z.string()),
      confidence: z.number(),
    })
  ),
  gaps: z.array(
    z.object({
      requirement: z.string(),
      suggestion: z.string(),
    })
  ),
  overallScore: z.number(),
});

export type OpportunityMatch = z.infer<typeof OpportunityMatchSchema>;

/**
 * Resume bullet point with evidence
 */
export const ResumeBulletSchema = z.object({
  bullet: z.string(),
  evidence: z.array(z.string()),
  skills: z.array(z.string()),
});

export type ResumeBullet = z.infer<typeof ResumeBulletSchema>;

/**
 * Career summary
 */
export const CareerSummarySchema = z.object({
  skills: z.array(SkillAnalysisSchema),
  experience: z.array(z.object({
    title: z.string(),
    evidence: z.array(z.string()),
  })),
  recommendations: z.array(z.string()),
});

export type CareerSummary = z.infer<typeof CareerSummarySchema>;
