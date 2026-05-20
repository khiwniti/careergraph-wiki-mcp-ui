# No Mock Data Policy

## Principle

**Production UI must never contain fake domain data.**

All data displayed in the CareerGraph Wiki MCP UI must come from:
1. Real wiki markdown files
2. Real source sync operations (GitHub, Vercel, Cloudflare)
3. Real user input
4. Rebuildable caches (SQLite, vector index, graph JSON)

## What is Forbidden

The following are **not allowed** in production UI code:

```typescript
// ❌ FORBIDDEN: Hardcoded career data
const projects = [
  { title: 'Senior Engineer', company: 'FAANG' },
  { title: 'Staff Engineer', company: 'Startup' },
];

// ❌ FORBIDDEN: Fake graph nodes
const mockNodes = [
  { id: 'react', label: 'React', type: 'skill' },
  { id: 'python', label: 'Python', type: 'skill' },
];

// ❌ FORBIDDEN: Decorative dashboards
const mockStats = {
  totalProjects: 42,
  totalSkills: 15,
  experienceYears: 8,
};
```

## What is Allowed

The following are **acceptable**:

```typescript
// ✅ ALLOWED: Empty states
if (pages.length === 0) {
  return <EmptyState onCreate={handleCreate} />;
}

// ✅ ALLOWED: Loading states
if (isLoading) {
  return <LoadingSpinner />;
}

// ✅ ALLOWED: Error states
if (error) {
  return <ErrorBanner error={error} onRetry={retry} />;
}

// ✅ ALLOWED: Fixture data in tests only
// (packages/test-fixtures/ is the only place for mock data)
```

## Fixture Isolation

Test fixtures must be isolated in `packages/test-fixtures/`:

```
packages/test-fixtures/
├── wiki-empty/       # Empty wiki state
├── wiki-small/       # Small wiki (5-10 pages)
├── wiki-large/       # Large wiki (500+ pages)
└── source-responses/ # Mock API responses for connectors
```

Fixtures are for:
- Unit tests
- Integration tests
- E2E tests
- Performance benchmarks

Fixtures are **not** for:
- Production UI defaults
- Placeholder content
- Demo data

## Enforcement

The no-mock-data policy is enforced by:

1. **Automated test**: `apps/web/tests/noMockDomainData.test.ts` scans for banned patterns
2. **Code review**: All PRs checked for hardcoded domain data
3. **Lint rules**: ESLint rules flag suspicious patterns

## Rationale

This policy exists because:

1. **Trust**: Users must trust that career claims are evidence-based
2. **Accuracy**: Fake data creates false expectations
3. **Maintainability**: Mock data becomes stale and misleading
4. **Integrity**: The wiki is a source of truth, not a demo

## Exceptions

The only exceptions are:

1. **Documentation examples**: Code snippets in docs may show example shapes
2. **Design mockups**: Figma/sketch files are exempt
3. **Test fixtures**: As described above

In all cases, the context must make it clear that the data is illustrative, not real.

## Related

- [Schema Contracts](../contracts/mcp-tools.md)
- [API Contracts](../contracts/openapi.yaml)
- [Test Fixtures](../packages/test-fixtures/README.md)
