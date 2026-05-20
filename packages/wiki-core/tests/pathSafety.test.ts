/**
 * Tests for path safety utilities
 */
import { describe, it, expect } from 'vitest';
import { 
  isPathSafe, 
  sanitizeSlug, 
  validateSlug, 
  resolveWikiPath, 
  getExtension, 
  isWikiFile 
} from '../src/pathSafety.js';

describe('Path Safety', () => {
  describe('isPathSafe', () => {
    it('should reject path traversal', () => {
      expect(isPathSafe('../etc/passwd')).toBe(false);
      expect(isPathSafe('..\\windows\\system32')).toBe(false);
      expect(isPathSafe('foo/../../bar')).toBe(false);
    });

    it('should reject unsafe characters', () => {
      expect(isPathSafe('foo:bar')).toBe(false);
      expect(isPathSafe('foo*bar')).toBe(false);
      expect(isPathSafe('foo?bar')).toBe(false);
    });

    it('should accept safe paths', () => {
      expect(isPathSafe('projects/my-project')).toBe(true);
      expect(isPathSafe('skills/typescript')).toBe(true);
    });
  });

  describe('sanitizeSlug', () => {
    it('should remove unsafe characters', () => {
      expect(sanitizeSlug('Hello World!')).toBe('Hello-World');
      expect(sanitizeSlug('C++/Python')).toBe('C-Python');
    });

    it('should normalize dashes', () => {
      expect(sanitizeSlug('foo---bar')).toBe('foo-bar');
    });

    it('should preserve safe characters', () => {
      expect(sanitizeSlug('my-project_v1.0')).toBe('my-project_v1.0');
    });
  });

  describe('validateSlug', () => {
    it('should reject empty slug', () => {
      const result = validateSlug('');
      expect(result.valid).toBe(false);
      expect(result.error).toContain('required');
    });

    it('should reject too long slug', () => {
      const longSlug = 'a'.repeat(201);
      const result = validateSlug(longSlug);
      expect(result.valid).toBe(false);
      expect(result.error).toContain('too long');
    });

    it('should reject invalid characters', () => {
      const result = validateSlug('foo:bar');
      expect(result.valid).toBe(false);
    });

    it('should accept valid slug', () => {
      const result = validateSlug('projects/my-project');
      expect(result.valid).toBe(true);
      expect(result.error).toBeUndefined();
    });
  });

  describe('getExtension', () => {
    it('should extract extension', () => {
      expect(getExtension('file.md')).toBe('.md');
      expect(getExtension('file.MD')).toBe('.md');
    });

    it('should return empty for no extension', () => {
      expect(getExtension('file')).toBe('');
    });
  });

  describe('isWikiFile', () => {
    it('should identify wiki files', () => {
      expect(isWikiFile('test.md')).toBe(true);
      expect(isWikiFile('test.markdown')).toBe(true);
      expect(isWikiFile('test.txt')).toBe(false);
    });
  });
});
