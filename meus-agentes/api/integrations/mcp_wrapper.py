# Ref: fase4-conhecimento-integracoes-factories.docx - Prompt 2 (Integrations Factory)
import time
import functools
import logging
from datetime import datetime, timezone
import asyncio

from api.services.db import get_workspace_db

logger = logging.getLogger(__name__)


class MCPToolsWithLog:
    """
    Wrapper for Agno tools (and MCP tools) that intercepts calls to track latency,
    success rates and parameter payloads into `integration_logs`.
    """

    @staticmethod
    def wrap_tool(agent_name: str, integration_name: str, tool_func):
        @functools.wraps(tool_func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            status_code = 200
            error_msg = ""
            payload = str(kwargs)

            try:
                # Call original tool synchronously (or we could await if async)
                result = tool_func(*args, **kwargs)
                return result
            except Exception as exc:
                status_code = 500
                error_msg = str(exc)
                raise
            finally:
                latency_ms = int((time.time() - start_time) * 1000)
                now = datetime.now(timezone.utc).isoformat()
                
                # We offload the log db insertion to avoid blocking the agent
                async def _log_integration_call():
                    db = await get_workspace_db()
                    try:
                        await db.execute(
                            "INSERT INTO integration_logs (agent, integration, action, latency_ms, status_code, error, payload, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                            (agent_name, integration_name, tool_func.__name__, latency_ms, status_code, error_msg, payload, now)
                        )
                        await db.commit()
                    except Exception as e:
                        logger.error(f"Failed to log integration call: {e}")
                    finally:
                        await db.close()

                asyncio.create_task(_log_integration_call())
        return wrapper
