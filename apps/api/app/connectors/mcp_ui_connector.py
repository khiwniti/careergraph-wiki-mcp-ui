"""
MCP-UI Connector for Remote Agent

Connects to MCP-UI specific features:
- Wiki page retrieval
- UI state context
- User interaction history
- Settings and configuration
"""
import json
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime


class MCPUIConnector:
    """
    Connector for MCP-UI operations.

    Provides context from wiki pages, UI state, and user interactions.
    """

    def __init__(self, wiki_root: Optional[str] = None):
        self.wiki_root = wiki_root or os.getenv("WIKI_ROOT", "./wiki")
        self._wiki_cache: Dict[str, str] = {}

    async def retrieve(self, query: str, limit: int = 5) -> List[str]:
        """
        Retrieve relevant MCP-UI context for a query.

        Args:
            query: User query string
            limit: Maximum number of context items to return

        Returns:
            List of context strings from MCP-UI
        """
        context_items = []
        query_lower = query.lower()

        # Search wiki pages
        wiki_context = await self._search_wiki(query_lower, limit)
        context_items.extend(wiki_context)

        # Search UI state
        if self._matches_ui_query(query_lower):
            ui_context = self._get_ui_context()
            context_items.extend(ui_context)

        # Search user history (if available)
        if "history" in query_lower or "previous" in query_lower:
            history_context = self._get_recent_history(limit // 2)
            context_items.extend(history_context)

        return context_items[:limit]

    async def _search_wiki(self, query_lower: str, limit: int) -> List[str]:
        """Search wiki pages for query."""
        results = []
        wiki_path = Path(self.wiki_root)

        if not wiki_path.exists():
            return results

        # Search index.md first
        index_file = wiki_path / "index.md"
        if index_file.exists():
            content = index_file.read_text(encoding="utf-8")
            if query_lower in content.lower():
                results.append(f"Wiki Index: {content[:500]}...")

        # Search all markdown files
        count = 0
        for md_file in wiki_path.rglob("*.md"):
            if count >= limit:
                break

            try:
                content = md_file.read_text(encoding="utf-8")
                if query_lower in content.lower():
                    # Extract relevant excerpt
                    excerpt = self._extract_excerpt(content, query_lower, 200)
                    results.append(f"Wiki: {md_file.name} - {excerpt}")
                    count += 1
            except Exception:
                continue

        return results

    def _extract_excerpt(self, content: str, query_lower: str, max_length: int) -> str:
        """Extract relevant excerpt from content."""
        # Find first occurrence of query
        index = content.lower().find(query_lower)
        if index == -1:
            return content[:max_length]

        # Extract context around the match
        start = max(0, index - 50)
        end = min(len(content), index + max_length)

        excerpt = content[start:end].strip()
        if start > 0:
            excerpt = "..." + excerpt
        if end < len(content):
            excerpt = excerpt + "..."

        return excerpt.replace("\n", " ").strip()

    def _matches_ui_query(self, query_lower: str) -> bool:
        """Check if query is about UI state."""
        ui_keywords = ["ui", "interface", "page", "view", "display", "show", "screen"]
        return any(kw in query_lower for kw in ui_keywords)

    def _get_ui_context(self) -> List[str]:
        """Get current UI state context."""
        return [
            "UI State: CareerGraph Wiki MCP-UI",
            "Available sections: Ask, Graph, Career, Sources, Repositories, Settings",
            "Current theme: Light/Dark (system preference)",
            "Layout: Responsive grid with navigation sidebar"
        ]

    def _get_recent_history(self, limit: int) -> List[str]:
        """Get recent user interaction history."""
        # In production, this would query a database
        # For now, return placeholder
        return [
            "History: User interactions are tracked for personalization",
            "Recent queries are stored for context continuity"
        ]

    async def get_wiki_page(self, path: str) -> Optional[str]:
        """Get a specific wiki page content."""
        cache_key = path
        if cache_key in self._wiki_cache:
            return self._wiki_cache[cache_key]

        file_path = Path(self.wiki_root) / path
        if not file_path.exists():
            return None

        content = file_path.read_text(encoding="utf-8")
        self._wiki_cache[cache_key] = content
        return content

    async def list_wiki_pages(self) -> List[str]:
        """List all wiki pages."""
        wiki_path = Path(self.wiki_root)
        if not wiki_path.exists():
            return []

        pages = []
        for md_file in wiki_path.rglob("*.md"):
            rel_path = md_file.relative_to(wiki_path)
            pages.append(str(rel_path))

        return sorted(pages)

    async def get_ui_config(self) -> Dict[str, Any]:
        """Get UI configuration."""
        return {
            "sections": ["ask", "graph", "career", "sources", "repos", "settings"],
            "features": {
                "askAnything": True,
                "graphViewer": True,
                "careerIntelligence": True,
                "sourceSync": True
            },
            "providers": {
                "wiki": self.wiki_root,
                "graph": "local",
                "api": os.getenv("NEXT_PUBLIC_API_URL", "http://localhost:8000")
            }
        }


# Global connector instance
connector = MCPUIConnector()


async def retrieve_mcp_context(query: str, limit: int = 5) -> List[str]:
    """
    Convenience function to retrieve MCP-UI context.

    Args:
        query: User query
        limit: Max results

    Returns:
        List of context strings
    """
    return await connector.retrieve(query, limit)


async def get_wiki_page(path: str) -> Optional[str]:
    """Get a specific wiki page."""
    return await connector.get_wiki_page(path)


async def list_wiki_pages() -> List[str]:
    """List all wiki pages."""
    return await connector.list_wiki_pages()
