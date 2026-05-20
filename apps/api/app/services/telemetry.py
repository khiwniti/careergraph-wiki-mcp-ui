"""
Telemetry Service for Agent Orchestration

Logs and tracks AI agent usage, performance, and costs.
"""
import json
import os
from typing import Dict, Any, Optional, List
from datetime import datetime
from pathlib import Path


class TelemetryService:
    """
    Tracks AI agent telemetry for monitoring and billing.

    Logs:
    - Request timestamps
    - Section IDs
    - Routing paths (REMOTE, LOCAL_NVIDIA, FALLBACK)
    - Latency
    - Token usage and costs
    - Success/error status
    """

    def __init__(self, log_file: Optional[str] = None):
        self.log_file = log_file or os.getenv("TELEMETRY_LOG", "data/telemetry.jsonl")
        self._ensure_log_dir()

    def _ensure_log_dir(self):
        """Ensure log directory exists."""
        log_path = Path(self.log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

    def log(
        self,
        section_id: str,
        prompt: str,
        routing_path: str,
        status: str,
        latency_ms: int,
        tokens_used: int = 0,
        cost: float = 0.0,
        error: Optional[str] = None
    ):
        """
        Log a telemetry event.

        Args:
            section_id: UI section (ask, graph, career, sources)
            prompt: User's prompt (truncated)
            routing_path: REMOTE, LOCAL_NVIDIA, or FALLBACK
            status: success, timeout, error
            latency_ms: Request latency in milliseconds
            tokens_used: Number of tokens consumed
            cost: Estimated cost in USD
            error: Optional error message
        """
        event = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "sectionId": section_id,
            "prompt": prompt[:100] if len(prompt) > 100 else prompt,
            "routingPath": routing_path,
            "status": status,
            "latencyMs": latency_ms,
            "tokensUsed": tokens_used,
            "cost": cost,
        }

        if error:
            event["error"] = error

        # Append to JSONL file
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(event) + "\n")
        except Exception as e:
            print(f"Telemetry log error: {e}")

    def get_recent_logs(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent telemetry logs."""
        logs = []
        log_path = Path(self.log_file)

        if not log_path.exists():
            return logs

        try:
            with open(log_path, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        logs.append(json.loads(line.strip()))
                    except json.JSONDecodeError:
                        continue
        except Exception:
            return []

        # Return most recent
        return logs[-limit:]

    def get_stats(self) -> Dict[str, Any]:
        """Get aggregated telemetry statistics."""
        logs = self.get_recent_logs(limit=1000)

        if not logs:
            return {
                "total_requests": 0,
                "avg_latency_ms": 0,
                "total_tokens": 0,
                "total_cost": 0.0,
                "routing_paths": {},
                "statuses": {}
            }

        total_latency = sum(log.get("latencyMs", 0) for log in logs)
        total_tokens = sum(log.get("tokensUsed", 0) for log in logs)
        total_cost = sum(log.get("cost", 0.0) for log in logs)

        routing_paths = {}
        statuses = {}

        for log in logs:
            path = log.get("routingPath", "UNKNOWN")
            status = log.get("status", "unknown")

            routing_paths[path] = routing_paths.get(path, 0) + 1
            statuses[status] = statuses.get(status, 0) + 1

        return {
            "total_requests": len(logs),
            "avg_latency_ms": total_latency / len(logs) if logs else 0,
            "total_tokens": total_tokens,
            "total_cost": total_cost,
            "routing_paths": routing_paths,
            "statuses": statuses
        }


# Global telemetry service instance
telemetry = TelemetryService()


def log_agent_request(
    section_id: str,
    prompt: str,
    routing_path: str,
    status: str,
    latency_ms: int,
    tokens_used: int = 0,
    cost: float = 0.0,
    error: Optional[str] = None
):
    """Convenience function to log agent requests."""
    telemetry.log(
        section_id=section_id,
        prompt=prompt,
        routing_path=routing_path,
        status=status,
        latency_ms=latency_ms,
        tokens_used=tokens_used,
        cost=cost,
        error=error
    )
