/**
 * Playwright E2E Tests for Wiki Management
 * 
 * Tests the full wiki management flow:
 * - Create page
 * - Edit page
 * - View page
 * - Delete page
 * - Lint issues
 */
import { test, expect } from '@playwright/test';

test.describe('Wiki Management', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to wiki page before each test
    await page.goto('/wiki');
  });

  test('should display empty state when no pages exist', async ({ page }) => {
    // Should show empty state or initialize button
    await expect(page).toHaveURL(/\/wiki/);
    
    // Look for empty state or page list
    const emptyState = page.locator('text=/empty/i').or(page.locator('text=/no pages/i'));
    const pageList = page.locator('[data-testid="wiki-pages"]');
    
    // At least one should exist
    const hasEmptyState = await emptyState.count() > 0;
    const hasPageList = await pageList.count() > 0;
    
    expect(hasEmptyState || hasPageList).toBe(true);
  });

  test('should create a new wiki page', async ({ page }) => {
    // Click create button
    const createButton = page.locator('button:has-text("Create"), button:has-text("New Page")');
    if (await createButton.count() > 0) {
      await createButton.click();
    } else {
      // Or navigate to create page
      await page.goto('/wiki/new');
    }
    
    // Fill in page details
    await page.fill('[name="slug"]', 'test-e2e-page');
    await page.fill('[name="title"]', 'E2E Test Page');
    await page.fill('textarea[name="content"]', '# Test\n\nThis is an E2E test page.');
    
    // Submit
    await page.click('button:has-text("Save"), button:has-text("Create")');
    
    // Should navigate to the new page or show success
    await page.waitForURL(/\/wiki\/.*test-e2e-page/);
  });

  test('should edit an existing page', async ({ page }) => {
    // Navigate to a page (assuming test data exists)
    await page.goto('/wiki/test-page');
    
    // Click edit
    const editButton = page.locator('button:has-text("Edit")');
    if (await editButton.count() > 0) {
      await editButton.click();
    } else {
      await page.goto('/wiki/test-page/edit');
    }
    
    // Update content
    await page.fill('[name="title"]', 'Updated Title');
    await page.fill('textarea[name="content"]', '# Updated\n\nUpdated content.');
    
    // Save
    await page.click('button:has-text("Save")');
    
    // Should show updated content
    await expect(page.locator('text=/Updated Title/i')).toBeVisible();
  });

  test('should show lint issues', async ({ page }) => {
    // Navigate to lint page or panel
    await page.goto('/wiki/lint');
    
    // Should show lint results or no issues
    const lintResults = page.locator('[data-testid="lint-results"]');
    const noIssues = page.locator('text=/no issues/i');
    
    expect((await lintResults.count() > 0) || (await noIssues.count() > 0)).toBe(true);
  });

  test('should delete a page', async ({ page }) => {
    // Create a test page first
    await page.goto('/wiki/new');
    await page.fill('[name="slug"]', 'delete-me');
    await page.fill('[name="title"]', 'Delete Me');
    await page.fill('textarea[name="content"]', 'To be deleted');
    await page.click('button:has-text("Save")');
    
    // Navigate to the page
    await page.waitForURL(/\/wiki\/.*delete-me/);
    
    // Click delete
    const deleteButton = page.locator('button:has-text("Delete")');
    if (await deleteButton.count() > 0) {
      await deleteButton.click();
      
      // Confirm deletion
      await page.click('button:has-text("Confirm")');
      
      // Should be redirected or show empty state
      await expect(page).not.toHaveURL(/delete-me/);
    }
  });

  test('should show backlinks', async ({ page }) => {
    // Navigate to a page with potential backlinks
    await page.goto('/wiki/test-page');
    
    // Backlinks section should exist
    const backlinksSection = page.locator('[data-testid="backlinks"], text=/backlinks/i');
    
    // May or may not have backlinks, but section should be present
    expect(await backlinksSection.count()).toBeGreaterThan(0);
  });
});
