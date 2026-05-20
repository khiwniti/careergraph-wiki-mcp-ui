// Search index abstraction
import { WikiPage } from '../parser.js';

export interface SearchIndex {
  /**
   * Index a page
   */
  index(page: WikiPage): Promise<void>;
  
  /**
   * Remove a page from the index
   */
  remove(slug: string): Promise<void>;
  
  /**
   * Search for pages
   */
  search(query: string): Promise<WikiPage[]>;
  
  /**
   * Rebuild the entire index
   */
  rebuild(pages: WikiPage[]): Promise<void>;
}

/**
 * No-op implementation for when no search backend is configured
 */
export class NoOpSearchIndex implements SearchIndex {
  async index(): Promise<void> {}
  async remove(): Promise<void> {}
  async search(): Promise<WikiPage[]> { return []; }
  async rebuild(): Promise<void> {}
}
