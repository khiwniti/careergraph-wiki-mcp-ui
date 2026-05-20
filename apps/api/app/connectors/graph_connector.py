"""
Graph Connector for Remote Agent

Connects to the knowledge graph to retrieve context for AI queries.
Supports:
- Graph traversal queries
- Skill and project lookups
- Relationship extraction
"""
import json
from pathlib import Path
from typing import List, Dict, Any, Optional


class GraphConnector:
    """
    Connector for knowledge graph operations.

    Retrieves relevant nodes and edges based on query context.
    """

    def __init__(self, graph_path: Optional[str] = None):
        self.graph_path = graph_path or "data/graph/knowledge_graph.json"
        self._graph_cache: Optional[Dict[str, Any]] = None

    def _load_graph(self) -> Dict[str, Any]:
        """Load graph from file with caching."""
        if self._graph_cache is not None:
            return self._graph_cache

        path = Path(self.graph_path)
        if not path.exists():
            return {"nodes": [], "edges": []}

        with open(path, "r", encoding="utf-8") as f:
            self._graph_cache = json.load(f)

        return self._graph_cache

    async def retrieve(self, query: str, limit: int = 5) -> List[str]:
        """
        Retrieve relevant graph context for a query.

        Args:
            query: User query string
            limit: Maximum number of context items to return

        Returns:
            List of context strings from graph
        """
        graph = self._load_graph()
        context_items = []

        query_lower = query.lower()

        # Search nodes by type
        nodes = graph.get("nodes", [])
        for node in nodes[:limit * 2]:  # Check more nodes for relevance
            node_type = node.get("type", "")
            properties = node.get("properties", {})

            # Check if query matches node type
            if self._matches_query(query_lower, node_type):
                context_items.append(
                    self._format_node_context(node)
                )

            # Check properties
            for key, value in properties.items():
                if self._matches_query(query_lower, str(value)):
                    context_items.append(
                        f"{key}: {value} (Type: {node_type})"
                    )

        # Search skills
        if "skill" in query_lower or "technology" in query_lower:
            skills = self._get_skills(graph, limit)
            context_items.extend(skills)

        # Search projects
        if "project" in query_lower or "work" in query_lower:
            projects = self._get_projects(graph, limit)
            context_items.extend(projects)

        return context_items[:limit]

    def _matches_query(self, query_lower: str, text: str) -> bool:
        """Check if text matches query keywords."""
        text_lower = text.lower()
        query_words = query_lower.split()

        # Exact match
        if query_lower in text_lower:
            return True

        # Word match
        for word in query_words:
            if len(word) > 3 and word in text_lower:
                return True

        return False

    def _format_node_context(self, node: Dict[str, Any]) -> str:
        """Format a node as context string."""
        node_id = node.get("id", "unknown")
        node_type = node.get("type", "unknown")
        properties = node.get("properties", {})

        parts = [f"Node: {node_id} (Type: {node_type})"]

        for key, value in properties.items():
            parts.append(f"  - {key}: {value}")

        return "\n".join(parts)

    def _get_skills(self, graph: Dict[str, Any], limit: int) -> List[str]:
        """Extract skills from graph."""
        skills = []
        for node in graph.get("nodes", []):
            if node.get("type") == "skill":
                props = node.get("properties", {})
                skill_name = props.get("name", node.get("id", ""))
                confidence = props.get("confidence", 0.5)
                skills.append(f"Skill: {skill_name} (confidence: {confidence:.2f})")

        return skills[:limit]

    def _get_projects(self, graph: Dict[str, Any], limit: int) -> List[str]:
        """Extract projects from graph."""
        projects = []
        for node in graph.get("nodes", []):
            if node.get("type") == "project":
                props = node.get("properties", {})
                name = props.get("name", node.get("id", ""))
                platform = props.get("platform", "unknown")
                url = props.get("url", "")
                projects.append(f"Project: {name} (Platform: {platform}, URL: {url})")

        return projects[:limit]

    async def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific node by ID."""
        graph = self._load_graph()

        for node in graph.get("nodes", []):
            if node.get("id") == node_id:
                return node

        return None

    async def get_connected_nodes(
        self,
        node_id: str,
        edge_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get nodes connected to a specific node."""
        graph = self._load_graph()
        connected = []

        for edge in graph.get("edges", []):
            if edge_type and edge.get("type") != edge_type:
                continue

            if edge.get("from") == node_id:
                connected.append(edge.get("to"))
            elif edge.get("to") == node_id:
                connected.append(edge.get("from"))

        # Fetch full nodes
        result = []
        for node in graph.get("nodes", []):
            if node.get("id") in connected:
                result.append(node)

        return result


# Global connector instance
connector = GraphConnector()


async def retrieve_graph_context(query: str, limit: int = 5) -> List[str]:
    """
    Convenience function to retrieve graph context.

    Args:
        query: User query
        limit: Max results

    Returns:
        List of context strings
    """
    return await connector.retrieve(query, limit)
