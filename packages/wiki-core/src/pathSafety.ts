/**
 * Wiki path safety utilities
 * Prevents path traversal attacks and ensures safe file operations
 */

/**
 * Characters that are unsafe in file paths
 */
const UNSAFE_CHARS = ['..', '/', '\\', ':', '*', '?', '"', '<', '>', '|'];

/**
 * Check if a path contains unsafe patterns
 */
export function isPathSafe(input: string): boolean {
  // Check for path traversal
  if (input.includes('../') || input.includes('..\\')) {
    return false;
  }
  
  // Check for unsafe characters
  for (const char of UNSAFE_CHARS) {
    if (input.includes(char)) {
      return false;
    }
  }
  
  // Check for absolute paths (simple check)
  if (input.startsWith('/') || input.startsWith('\\') || /^[A-Za-z]:/.test(input)) {
    return false;
  }
  
  return true;
}

/**
 * Sanitize a slug for safe file use
 */
export function sanitizeSlug(slug: string): string {
  // Remove unsafe characters
  let sanitized = slug.replace(/[^a-zA-Z0-9-_./]/g, '-');
  
  // Normalize multiple dashes
  sanitized = sanitized.replace(/-+/g, '-');
  
  // Remove leading/trailing dashes
  sanitized = sanitized.replace(/^-|-$/g, '');
  
  return sanitized;
}

/**
 * Validate a wiki page slug
 */
export function validateSlug(slug: string): { valid: boolean; error?: string } {
  if (!slug) {
    return { valid: false, error: 'Slug is required' };
  }
  
  if (slug.length > 200) {
    return { valid: false, error: 'Slug is too long (max 200 chars)' };
  }
  
  if (!/^[a-zA-Z0-9-_./]+$/.test(slug)) {
    return { valid: false, error: 'Slug contains invalid characters' };
  }
  
  if (slug.startsWith('/') || slug.endsWith('/')) {
    return { valid: false, error: 'Slug cannot start or end with /' };
  }
  
  return { valid: true };
}

/**
 * Resolve a wiki path safely relative to wiki root
 */
export function resolveWikiPath(wikiRoot: string, slug: string): string {
  const normalized = slug.replace(/^\.?\//, '');
  const resolved = wikiRoot.endsWith('/') 
    ? `${wikiRoot}${normalized}`
    : `${wikiRoot}/${normalized}`;
  
  // Ensure no path traversal
  if (!isPathSafe(normalized)) {
    throw new Error('Path traversal attempt detected');
  }
  
  return resolved;
}

/**
 * Extract file extension safely
 */
export function getExtension(filename: string): string {
  const parts = filename.split('.');
  if (parts.length > 1) {
    return `.${parts[parts.length - 1]}`.toLowerCase();
  }
  return '';
}

/**
 * Check if file is a valid wiki markdown file
 */
export function isWikiFile(filename: string): boolean {
  const ext = getExtension(filename);
  return ext === '.md' || ext === '.markdown';
}
