"""
Remote Agent Orchestrator

Implements the AI Agent Orchestration Specification v1:
- Routes queries to appropriate AI agent (Remote MCP, NVIDIA API, or Fallback)
- Section-scoped personas
- Budget & rate limiting
- Telemetry & audit logging
"""
import os
import json
import time
import httpx
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum


class RoutingPath(Enum):
    REMOTE = "REMOTE"
    LOCAL_NVIDIA = "LOCAL_NVIDIA"
    FALLBACK = "FALLBACK"


class AgentStatus(Enum):
    SUCCESS = "success"
    TIMEOUT = "timeout"
    ERROR = "error"
    BUDGET_EXCEEDED = "budget_exceeded"


class RemoteAgentOrchestrator:
    """
    Orchestrates AI agent routing based on environment configuration.

    Routing Priority:
    1. Remote MCP Agent (if REMOTE_AGENT_ENDPOINT is defined)
    2. Managed Local Agent (if NVIDIA_API_KEY is defined)
    3. Prerecorded Fallback (if cost limits hit or no API keys)
    """

    def __init__(self):
        self.remote_endpoint = os.getenv("REMOTE_AGENT_ENDPOINT")
        self.remote_token = os.getenv("REMOTE_AGENT_TOKEN")
        self.nvidia_api_key = os.getenv("NVIDIA_API_KEY")
        self.nvidia_model = os.getenv("NVIDIA_MODEL", "meta/llama-3.1-70b-instruct")
        self.budget_daily = float(os.getenv("AI_BUDGET_DAILY", "5.00"))
        self.force_demo_mode = os.getenv("FORCE_DEMO_MODE", "false").lower() == "true"

        # Budget tracking (in-memory, use Redis for production)
        self.spent_today = 0.0
        self.request_count = 0

        # Section personas
        self.personas = self._load_personas()

    def _load_personas(self) -> Dict[str, Dict[str, Any]]:
        """Load section-scoped personas."""
        return {
            "ask": {
                "name": "Ask Agent",
                "scope": ["wiki", "knowledge", "qa"],
                "system_prompt": """You are a helpful assistant that answers questions based ONLY on the provided wiki evidence.
Rules:
1. Only use information from the provided context
2. Cite your sources with paths
3. If the answer isn't in the context, say you don't know
4. Be concise and accurate"""
            },
            "graph": {
                "name": "Graph Agent",
                "scope": ["knowledge-graph", "nodes", "edges", "relationships"],
                "system_prompt": """You are a knowledge graph analysis agent.
Rules:
1. Describe node and edge relationships
2. Identify skill and project connections
3. Highlight important patterns
4. Use graph terminology (nodes, edges, paths)"""
            },
            "career": {
                "name": "Career Agent",
                "scope": ["work-history", "skills", "projects", "experience"],
                "system_prompt": """You are a career intelligence agent.
Rules:
1. Focus on professional experience and skills
2. Connect projects to career growth
3. Highlight achievements and technologies
4. Provide actionable career insights"""
            },
            "sources": {
                "name": "Sources Agent",
                "scope": ["github", "vercel", "cloudflare", "integrations"],
                "system_prompt": """You are a source integration agent.
Rules:
1. Track data source connections
2. Monitor sync status
3. Report on integration health
4. Suggest optimization opportunities"""
            }
        }

    async def route_query(
        self,
        section_id: str,
        prompt: str,
        context_tags: Optional[List[str]] = None,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        Route a query to the appropriate agent based on configuration.

        Args:
            section_id: The UI section originating the query
            prompt: User's question/prompt
            context_tags: Optional tags for additional context
            stream: Whether to stream the response

        Returns:
            Response dict with text, usedTools, latencyMs, costTokens
        """
        start_time = time.time()
        routing_path = RoutingPath.FALLBACK.value
        status = AgentStatus.SUCCESS.value
        error_msg = None

        try:
            # Check budget
            if self.spent_today >= self.budget_daily:
                routing_path = RoutingPath.FALLBACK.value
                status = AgentStatus.BUDGET_EXCEEDED.value
                return await self._fallback_response(prompt, section_id)

            # Force demo mode check
            if self.force_demo_mode:
                routing_path = RoutingPath.FALLBACK.value
                status = AgentStatus.SUCCESS.value
                return await self._fallback_response(prompt, section_id)

            # Route based on configuration
            if self.remote_endpoint:
                routing_path = RoutingPath.REMOTE.value
                response = await self._route_to_remote(prompt, section_id, context_tags, stream)
                status = AgentStatus.SUCCESS.value
                return response

            if self.nvidia_api_key:
                routing_path = RoutingPath.LOCAL_NVIDIA.value
                response = await self._route_to_nvidia(prompt, section_id, context_tags)
                status = AgentStatus.SUCCESS.value
                return response

            # Default to fallback
            routing_path = RoutingPath.FALLBACK.value
            return await self._fallback_response(prompt, section_id)

        except Exception as e:
            status = AgentStatus.ERROR.value
            error_msg = str(e)
            # Always fall back to prerecorded response on error
            return await self._fallback_response(prompt, section_id)

        finally:
            # Record telemetry
            latency_ms = int((time.time() - start_time) * 1000)
            self._log_telemetry(
                section_id=section_id,
                prompt=prompt,
                routing_path=routing_path,
                status=status,
                latency_ms=latency_ms,
                error=error_msg
            )

    async def _route_to_remote(
        self,
        prompt: str,
        section_id: str,
        context_tags: Optional[List[str]],
        stream: bool
    ) -> Dict[str, Any]:
        """Route to remote MCP agent endpoint."""
        persona = self.personas.get(section_id, self.personas["ask"])

        payload = {
            "sectionId": section_id,
            "prompt": prompt,
            "persona": {
                "name": persona["name"],
                "scope": persona["scope"],
                "systemPrompt": persona["system_prompt"]
            },
            "contextTags": context_tags or [],
            "stream": stream
        }

        headers = {
            "Content-Type": "application/json",
        }

        if self.remote_token:
            headers["Authorization"] = f"Bearer {self.remote_token}"

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.remote_endpoint,
                json=payload,
                headers=headers
            )
            response.raise_for_status()
            result = response.json()

        # Parse remote response
        return {
            "text": result.get("text", ""),
            "usedTools": result.get("usedTools", []),
            "latencyMs": result.get("latencyMs", 0),
            "costTokens": result.get("costTokens", 0),
            "citations": result.get("citations", []),
            "confidence": result.get("confidence", 0.0)
        }

    async def _route_to_nvidia(
        self,
        prompt: str,
        section_id: str,
        context_tags: Optional[List[str]]
    ) -> Dict[str, Any]:
        """Route to local NVIDIA API."""
        from app.services.nvidia_client import NVIDIAClient
        from app.connectors.graph_connector import GraphConnector
        from app.connectors.mcp_ui_connector import MCPUIConnector

        persona = self.personas.get(section_id, self.personas["ask"])

        # Get context from Graph RAG and MCP-UI connectors
        context_parts = []

        try:
            graph = GraphConnector()
            graph_context = await graph.retrieve(prompt, limit=3)
            if graph_context:
                context_parts.append("### Knowledge Graph Context\n" + "\n".join(graph_context))
        except Exception as e:
            pass

        try:
            mcp = MCPUIConnector()
            mcp_context = await mcp.retrieve(prompt, limit=3)
            if mcp_context:
                context_parts.append("### MCP-UI Context\n" + "\n".join(mcp_context))
        except Exception as e:
            pass

        context = "\n\n".join(context_parts) if context_parts else "No additional context available."

        system_prompt = persona["system_prompt"]
        user_prompt = f"""Context from wiki and knowledge graph:
{context}

Question: {prompt}

Answer based only on the provided evidence:"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        client = NVIDIAClient()
        response = await client.chat_completion(messages, max_tokens=512)

        answer = response["choices"][0]["message"]["content"]
        tokens_used = response.get("usage", {}).get("total_tokens", 0)

        # Estimate cost (NVIDIA API pricing)
        cost = (tokens_used * 0.0001)  # Rough estimate

        return {
            "text": answer,
            "usedTools": ["nvidia_llm"],
            "latencyMs": 0,  # Will be calculated by orchestrator
            "costTokens": tokens_used,
            "cost": cost,
            "confidence": 0.8
        }

    async def _fallback_response(self, prompt: str, section_id: str) -> Dict[str, Any]:
        """Return prerecorded fallback response."""
        fallbacks = {
            "ask": {
                "text": "I'm currently running in demo mode. To get AI-powered answers, please configure an API key or remote agent endpoint.",
                "usedTools": [],
                "latencyMs": 0,
                "costTokens": 0,
                "confidence": 0.0,
                "demoMode": True
            },
            "graph": {
                "text": "Graph analysis is available when connected to a knowledge graph backend. The graph viewer shows nodes (projects, skills) and edges (relationships).",
                "usedTools": [],
                "latencyMs": 0,
                "costTokens": 0,
                "confidence": 0.5,
                "demoMode": True
            },
            "career": {
                "text": "Career intelligence features require API configuration. Once enabled, I can analyze your skills, projects, and experience.",
                "usedTools": [],
                "latencyMs": 0,
                "costTokens": 0,
                "confidence": 0.5,
                "demoMode": True
            }
        }

        fallback = fallbacks.get(section_id, fallbacks["ask"])
        return {
            **fallback,
            "routingPath": "FALLBACK"
        }

    def _log_telemetry(
        self,
        section_id: str,
        prompt: str,
        routing_path: str,
        status: str,
        latency_ms: int,
        error: Optional[str] = None
    ):
        """Log telemetry for audit and monitoring."""
        from app.services.telemetry import log_agent_request

        # Log to telemetry service
        log_agent_request(
            section_id=section_id,
            prompt=prompt,
            routing_path=routing_path,
            status=status,
            latency_ms=latency_ms,
            error=error
        )

        # Track budget
        self.request_count += 1

        # Log to console for debugging
        print(f"[Agent Telemetry] section={section_id} path={routing_path} status={status} latency={latency_ms}ms")


# Global orchestrator instance
orchestrator = RemoteAgentOrchestrator()


async def ask_with_orchestration(
    section_id: str,
    prompt: str,
    context_tags: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Main entry point for orchestrated AI queries.

    Args:
        section_id: UI section (ask, graph, career, sources)
        prompt: User's question
        context_tags: Optional context tags

    Returns:
        Response dict with answer and metadata
    """
    return await orchestrator.route_query(section_id, prompt, context_tags)
