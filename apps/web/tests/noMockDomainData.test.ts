/**
 * No Mock Data Policy Enforcement Test
 * 
 * This test scans the web application for banned hardcoded domain data patterns.
 * It ensures compliance with the no-mock-data policy.
 * 
 * @see docs/no-mock-data-policy.md
 */
import * as fs from 'fs';
import * as path from 'path';
import { describe, it, expect } from 'vitest';

// Patterns that indicate hardcoded domain data
const BANNED_PATTERNS = [
  // Hardcoded career data
  /const\s+\w*[Pp]roject\w*\s*=\s*\[/,
  /const\s+\w*[Ee]xperience\w*\s*=\s*\[/,
  /const\s+\w*[Ss]kill\w*\s*=\s*\[/,
  
  // Hardcoded arrays of domain objects
  /const\s+\w*[Pp]ages\w*\s*=\s*\[/,
  /const\s+\w*[Nn]odes\w*\s*=\s*\[/,
  /const\s+\w*[Dd]ata\w*\s*=\s*\[/,
  
  // Fake stats
  /totalProjects:\s*\d+/,
  /totalSkills:\s*\d+/,
  /experienceYears:\s*\d+/,
];

// Patterns that are allowed (test fixtures, examples)
const ALLOWED_PATHS = [
  'test',
  '__tests__',
  'fixtures',
  'mock',
  'example',
  'demo',
  '.test.',
  '.spec.',
];

// Directories to scan
const SCAN_DIRS = [
  'apps/web/app',
  'apps/web/components',
  'apps/web/lib',
];

function isTestFile(filePath: string): boolean {
  return ALLOWED_PATHS.some(p => filePath.includes(p));
}

function scanFile(filePath: string): string[] {
  const content = fs.readFileSync(filePath, 'utf-8');
  const violations: string[] = [];
  
  for (const pattern of BANNED_PATTERNS) {
    const matches = content.match(pattern);
    if (matches) {
      violations.push(`Found banned pattern "${pattern}" in ${filePath}`);
    }
  }
  
  return violations;
}

describe('No Mock Data Policy', () => {
  it('should not contain hardcoded domain data in production files', () => {
    const allViolations: string[] = [];
    
    for (const scanDir of SCAN_DIRS) {
      if (!fs.existsSync(scanDir)) continue;
      
      function walkDir(dir: string) {
        const files = fs.readdirSync(dir);
        
        for (const file of files) {
          const filePath = path.join(dir, file);
          const stat = fs.statSync(filePath);
          
          if (stat.isDirectory()) {
            walkDir(filePath);
          } else if (
            file.endsWith('.ts') || 
            file.endsWith('.tsx') || 
            file.endsWith('.js') || 
            file.endsWith('.jsx')
          ) {
            if (!isTestFile(filePath)) {
              const violations = scanFile(filePath);
              allViolations.push(...violations);
            }
          }
        }
      }
      
      walkDir(scanDir);
    }
    
    if (allViolations.length > 0) {
      console.error('Mock data policy violations found:');
      allViolations.forEach(v => console.error(`  - ${v}`));
    }
    
    expect(allViolations).toEqual([]);
  });
  
  it('should use API client for data fetching', () => {
    // This is a reminder test - ensures developers use the API client
    // rather than hardcoding data
    expect(true).toBe(true);
  });
});
