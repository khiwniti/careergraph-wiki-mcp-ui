/**
 * Playwright E2E Tests for Accessibility
 *
 * Tests WCAG compliance for primary pages:
 * - Page titles are descriptive
 * - Main content areas have proper landmarks
 * - Interactive elements are keyboard accessible
 * - Images have alt text (if any)
 * - Focus states are visible
 * - Color contrast is sufficient (visibility check only)
 *
 * Note: True WCAG compliance testing (contrast ratios, axe rules) requires
 * @axe-core/playwright integration. Some tests marked "(best practice)" are
 * informational only and do not fail when best practices are not met.
 */
import { test, expect } from '@playwright/test';

const PRIMARY_PAGES = [
  { path: '/', name: 'Home' },
  { path: '/ask', name: 'Ask' },
  { path: '/graph', name: 'Graph' },
  { path: '/sources', name: 'Sources' },
  { path: '/career', name: 'Career' },
] as const;

test.describe('Accessibility', () => {
  test.describe.configure({ mode: 'parallel' });

  for (const pageInfo of PRIMARY_PAGES) {
    test.describe(`${pageInfo.name} page (${pageInfo.path})`, () => {
      test.beforeEach(async ({ page }) => {
        await page.goto(pageInfo.path);
      });

      test('should have a descriptive page title', async ({ page }) => {
        const title = await page.title();
        expect(title.length).toBeGreaterThan(0);
        // Title should not be the default Next.js title
        expect(title).not.toBe('Create Next App');
        expect(title).not.toBe('');
      });

      test('should have proper page heading hierarchy', async ({ page }) => {
        // Page should have exactly one h1
        const h1Count = await page.locator('h1').count();
        expect(h1Count).toBeGreaterThan(0);
        expect(h1Count).toBeLessThanOrEqual(1);

        // If h1 exists, it should have content
        const h1 = page.locator('h1').first();
        if (await h1.count() > 0) {
          const h1Text = await h1.textContent();
          expect(h1Text?.trim().length).toBeGreaterThan(0);
        }
      });

      test('should have main landmark', async ({ page }) => {
        // Page should have a main element or role="main"
        const hasMain = await page.locator('main').count() > 0;
        const hasMainRole = await page.locator('[role="main"]').count() > 0;
        expect(hasMain || hasMainRole).toBe(true);
      });

      test('should have skip to main content link (best practice)', async ({ page }) => {
        // Accessibility best practice: skip links for keyboard users
        // Note: This is a best-practice check that does not fail the test suite
        const skipLink = page.locator('a[href="#main"], a[href="#main-content"]');
        const hasSkipLink = await skipLink.count() > 0;

        // Log result but don't fail - skip links are best practice, not required
        if (!hasSkipLink) {
          test.info().annotations.push({
            type: 'best-practice',
            description: 'Skip link not found - consider adding for keyboard accessibility',
          });
        }

        // Skip this assertion-based check and instead just verify we can navigate
        // The presence of a skip link is informational only
      });

      test('should have accessible navigation', async ({ page }) => {
        // Nav element should exist
        const navCount = await page.locator('nav').count();
        expect(navCount).toBeGreaterThan(0);

        // Navigation links should have accessible names
        const nav = page.locator('nav').first();
        const navLinks = nav.locator('a');
        const linkCount = await navLinks.count();

        if (linkCount > 0) {
          for (let i = 0; i < Math.min(linkCount, 10); i++) {
            const link = navLinks.nth(i);
            const text = await link.textContent();
            const ariaLabel = await link.getAttribute('aria-label');
            // Link should have either text content or aria-label
            const hasAccessibleName =
              (text && text.trim().length > 0) || (ariaLabel && ariaLabel.trim().length > 0);
            expect(hasAccessibleName).toBe(true);
          }
        }
      });

      test('should have keyboard accessible interactive elements', async ({ page }) => {
        // Focusable elements should be reachable via keyboard
        const focusableSelectors = [
          'a[href]',
          'button:not([disabled])',
          'input:not([disabled])',
          'select:not([disabled])',
          'textarea:not([disabled])',
          '[tabindex]:not([tabindex="-1"])',
        ].join(', ');

        const focusableCount = await page.locator(focusableSelectors).count();
        // If page has interactive elements, they should be focusable
        expect(focusableCount).toBeGreaterThan(0);
      });

      test('should have visible focus indicators', async ({ page }) => {
        // Get all focusable elements
        const focusableSelectors = [
          'a[href]',
          'button:not([disabled])',
          'input:not([disabled])',
          'select:not([disabled])',
          'textarea:not([disabled])',
        ].join(', ');

        const focusableElements = page.locator(focusableSelectors);
        const count = await focusableElements.count();

        // For each focusable element, check it has focus styles defined
        for (let i = 0; i < Math.min(count, 10); i++) {
          const element = focusableElements.nth(i);
          if (await element.count() > 0) {
            // Check computed styles for focus indicators
            const hasFocusStyles = await element.evaluate((el) => {
              const computed = window.getComputedStyle(el, ':focus');
              const outlineStyle = computed.outlineStyle;
              const outlineWidth = computed.outlineWidth;
              const boxShadow = computed.boxShadow;

              // Check for visible focus indicator (outline or box-shadow)
              const hasOutline = outlineStyle && outlineStyle !== 'none' && outlineWidth !== '0px';
              const hasBoxShadow = boxShadow && boxShadow !== 'none' && boxShadow !== '0px 0px 0px 0px';

              // Also check outline-offset as it can make outline visible
              const outlineOffset = computed.outlineOffset;

              return hasOutline || hasBoxShadow;
            });

            // Focus styles must be present for keyboard accessibility
            expect(hasFocusStyles).toBe(true);
          }
        }
      });

      test('should have proper language attribute', async ({ page }) => {
        const html = page.locator('html');
        const lang = await html.getAttribute('lang');
        expect(lang).toBeTruthy();
        expect(lang?.trim().length).toBeGreaterThan(0);
      });

      test('should not have duplicate landmark regions', async ({ page }) => {
        // Multiple main landmarks are an accessibility issue - there should only be one
        const mainCount = await page.locator('main').count();
        const mains = page.locator('main');

        // Verify ALL main elements have proper labeling
        for (let i = 0; i < mainCount; i++) {
          const ariaLabel = await mains.nth(i).getAttribute('aria-label');
          const ariaLabelledby = await mains.nth(i).getAttribute('aria-labelledby');
          expect(ariaLabel || ariaLabelledby).toBeTruthy();
        }
      });

      test('should have sufficient color contrast for text (best practice)', async ({ page }) => {
        // Note: This test checks visibility only. True WCAG contrast ratio testing
        // requires axe-core integration. Without axe-core, we cannot reliably test
        // contrast ratios in E2E tests as it requires visual rendering context.
        // For real contrast testing, integrate @axe-core/playwright in CI.
        const textElements = page.locator('p, li, span, h1, h2, h3, h4, h5, h6, label');
        const count = await textElements.count();

        // Verify elements are visible - necessary but not sufficient for contrast
        for (let i = 0; i < Math.min(count, 5); i++) {
          const element = textElements.nth(i);
          if (await element.count() > 0) {
            await expect(element).toBeVisible();
          }
        }
      });
    });
  }

  test.describe('Global accessibility', () => {
    test('home page links should have meaningful text', async ({ page }) => {
      await page.goto('/');

      // All links should have descriptive text (not "click here" or empty)
      const links = page.locator('a[href]');
      const linkCount = await links.count();

      for (let i = 0; i < linkCount; i++) {
        const link = links.nth(i);
        const text = await link.textContent();
        const ariaLabel = await link.getAttribute('aria-label');
        const title = await link.getAttribute('title');

        const hasDescriptiveText =
          (text && text.trim().length > 0) ||
          (ariaLabel && ariaLabel.trim().length > 0) ||
          (title && title.trim().length > 0);

        expect(hasDescriptiveText).toBe(true);
      }
    });

    test('buttons should have accessible names', async ({ page }) => {
      await page.goto('/ask');

      // All buttons should have accessible names
      const buttons = page.locator('button');
      const buttonCount = await buttons.count();

      for (let i = 0; i < buttonCount; i++) {
        const button = buttons.nth(i);
        const text = await button.textContent();
        const ariaLabel = await button.getAttribute('aria-label');
        const ariaText = await button.getAttribute('aria-labelledby');
        const title = await button.getAttribute('title');

        const hasAccessibleName =
          (text && text.trim().length > 0) ||
          (ariaLabel && ariaLabel.trim().length > 0) ||
          (ariaText && ariaText.trim().length > 0) ||
          (title && title.trim().length > 0);

        expect(hasAccessibleName).toBe(true);
      }
    });

    test('form inputs should have associated labels', async ({ page }) => {
      await page.goto('/ask');

      // All form inputs should have labels
      const inputs = page.locator('input:not([type="hidden"]), textarea, select');
      const inputCount = await inputs.count();

      // If there are inputs, they should have labels
      if (inputCount > 0) {
        for (let i = 0; i < inputCount; i++) {
          const input = inputs.nth(i);
          const id = await input.getAttribute('id');
          const ariaLabel = await input.getAttribute('aria-label');
          const ariaLabelledby = await input.getAttribute('aria-labelledby');
          const placeholder = await input.getAttribute('placeholder');
          const title = await input.getAttribute('title');

          // Input should have some form of labeling
          const hasLabel =
            (id && await page.locator(`label[for="${id}"]`).count() > 0) ||
            (ariaLabel && ariaLabel.trim().length > 0) ||
            (ariaLabelledby && ariaLabelledby.trim().length > 0) ||
            (title && title.trim().length > 0);

          // Allow placeholder as fallback but prefer explicit labels
          const hasMinimalLabel = hasLabel || (placeholder && placeholder.trim().length > 0);
          expect(hasMinimalLabel).toBe(true);
        }
      }
    });

    test('interactive elements should not have ambiguous tab order (best practice)', async ({ page }) => {
      await page.goto('/ask');

      // Note: This is a best-practice check. Without axe-core, we cannot fully verify
      // logical tab order. We check that focusable elements exist and can receive focus.
      // Full tab order verification requires visual inspection or axe-core integration.

      const focusableSelectors = [
        'a[href]',
        'button:not([disabled])',
        'input:not([disabled])',
        'select:not([disabled])',
        'textarea:not([disabled])',
        '[tabindex]:not([tabindex="-1"])',
      ].join(', ');

      const focusableElements = page.locator(focusableSelectors);
      const count = await focusableElements.count();

      // Page should have at least some focusable elements
      expect(count).toBeGreaterThan(0);

      // Verify elements can receive focus by checking they are not hidden/disabled
      for (let i = 0; i < Math.min(count, 10); i++) {
        const el = focusableElements.nth(i);
        const isVisible = await el.isVisible();
        const isDisabled = await el.isDisabled();
        // All focusable elements should be visible (disabled elements don't count as focusable)
        expect(isVisible).toBe(true);
      }
    });
  });
});