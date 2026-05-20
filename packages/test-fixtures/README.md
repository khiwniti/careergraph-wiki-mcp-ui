# Test Fixtures

This package contains test fixtures for CareerGraph Wiki MCP UI.

## Fixture Directories

- `wiki-empty/` - Empty wiki state for testing initialization
- `wiki-small/` - Small wiki with a few pages for basic tests
- `wiki-large/` - Large wiki (500+ pages) for performance tests
- `source-responses/` - Mock source API responses for connector tests

## Usage

```bash
# Use in tests
import { loadWikiFixture } from '@careergraph/test-fixtures';

const wiki = await loadWikiFixture('wiki-small');
```
