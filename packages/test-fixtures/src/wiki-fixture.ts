/**
 * Wiki fixture helpers
 */

import * as fs from 'fs';
import * as path from 'path';

export interface WikiFixture {
  name: string;
  pages: Array<{
    path: string;
    content: string;
  }>;
}

/**
 * Load a wiki fixture by name
 */
export function loadWikiFixture(name: string): WikiFixture {
  const fixtureDir = path.join(__dirname, '..', name);
  
  if (!fs.existsSync(fixtureDir)) {
    throw new Error(`Wiki fixture not found: ${name}`);
  }
  
  const pages: Array<{ path: string; content: string }> = [];
  
  function walkDir(dir: string) {
    const files = fs.readdirSync(dir);
    for (const file of files) {
      const filePath = path.join(dir, file);
      const stat = fs.statSync(filePath);
      if (stat.isDirectory()) {
        walkDir(filePath);
      } else if (file.endsWith('.md')) {
        pages.push({
          path: filePath,
          content: fs.readFileSync(filePath, 'utf-8'),
        });
      }
    }
  }
  
  walkDir(fixtureDir);
  
  return {
    name,
    pages,
  };
}
