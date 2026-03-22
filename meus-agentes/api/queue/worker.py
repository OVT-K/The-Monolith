# Ref: fase1-doc-tecnico-prompts-cursor.docx - Prompt 4 (TaskWorker)
"""TaskWorker — consumes the queue, runs agents, persists status and emits SSE."""

import asyncio
import uuid
from datetime import datetime, timezone

from agno.utils.log import logger

from api.queue.models import TaskPayload
from api.queue.retry import should_retry, backoff_seconds
from api.services.db import get_workspace_db


async def _update_task_status(
    task_id: str, status: str, result: str = "", tokens_used: int = 0, model_used: str = "Unknown"
) -> None:
    """Persist task status change to the workspace.db."""
    now = datetime.now(timezone.utc).isoformat()
    db = await get_workspace_db()
    try:
        await db.execute(
            "UPDATE tasks SET status = ?, result = ?, updated_at = ?, tokens_used = ?, model_used = ? WHERE id = ?",
            (status, result, now, tokens_used, model_used, task_id),
        )
        await db.commit()
    finally:
        await db.close()


async def task_worker_loop(queue: asyncio.Queue) -> None:
    """Infinite worker loop — dequeues and executes tasks until cancelled."""
    while True:
        payload: TaskPayload = await queue.get()
        try:
            await _execute_task(payload, queue)
        except asyncio.CancelledError:
            queue.task_done()
            raise
        except Exception as exc:
            logger.error(f"[worker] Unexpected error for task {payload.id}: {exc}")
        finally:
            queue.task_done()


async def _execute_task(payload: TaskPayload, queue: asyncio.Queue) -> None:
    """Execute a single task: run the agent, persist result, handle errors."""
    logger.info(f"[worker] Starting task {payload.id} (agent={payload.agent})")
    await _update_task_status(payload.id, "running")

    try:
        from agent_factory import get_agent

        agent = get_agent(payload.agent)

        result_obj = await asyncio.wait_for(
            asyncio.get_event_loop().run_in_executor(
                None, lambda: agent.run(payload.message)
            ),
            timeout=payload.timeout_seconds,
        )
        content = (
            result_obj.content
            if hasattr(result_obj, "content")
            else str(result_obj)
        )
        
        # Telemetry parsing for financial metrics
        input_tokens = getattr(getattr(result_obj, "metrics", None), "input_tokens", 0)
        output_tokens = getattr(getattr(result_obj, "metrics", None), "output_tokens", 0)
        # fallback approximation
        if input_tokens == 0 and output_tokens == 0:
             tokens_used = int(len(content) / 4) + int(len(payload.message) / 4)
        else:
             tokens_used = input_tokens + output_tokens

        await _update_task_status(payload.id, "done", result=content, tokens_used=tokens_used, model_used=getattr(agent.model, "id", "Groq-llama-3.3-70b-versatile" if agent.model else "Unknown"))
        logger.info(f"[worker] Task {payload.id} completed.")
        
        from api.services.notification_service import notification_service
        await notification_service.create(
            user_id=payload.user_id,
            type_="task_done",
            title="Tarefa concluída",
            body=f"Agente '{payload.agent}' resolveu o card."
        )

    except asyncio.TimeoutError:
        logger.warning(f"[worker] Task {payload.id} timed out.")
        await _update_task_status(payload.id, "error", result="Timeout exceeded.")

    except Exception as exc:
        logger.error(f"[worker] Task {payload.id} failed: {exc}")
        
        # Fallback to Gemini if RateLimit or generic connection error
        error_str = str(exc).lower()
        if "rate_limit" in error_str or "timeout" in error_str or "service_unavailable" in error_str:
            logger.warning(f"[Fallback] Groq failed. Switching to Gemini for task {payload.id}")
            try:
                from agno.models.google import Gemini
                agent = get_agent(payload.agent)
                agent.model = Gemini(id="gemini-2.5-flash")
                
                result_obj = await asyncio.to_thread(agent.run, payload.message)
                content = result_obj.content if hasattr(result_obj, "content") else str(result_obj)
                
                await _update_task_status(payload.id, "done", result=content)
                logger.info(f"[worker] Task {payload.id} completed via Gemini fallback.")
                return
            except Exception as fb_exc:
                logger.error(f"[Fallback] Gemini also failed: {fb_exc}")

        if should_retry(payload):
            wait = backoff_seconds(payload.retry_count)
            logger.info(
                f"[worker] Retrying task {payload.id} in {wait}s "
                f"(attempt {payload.retry_count + 1}/{payload.max_retries})"
            )
            payload.retry_count += 1
            await _update_task_status(payload.id, "error", result=f"Waiting retry... {exc}")
            
            # Simple async delay logic since queue payload doesn't support delay intrinsically
            async def _delayed_put():
                await asyncio.sleep(wait)
                await queue.put(payload)
            asyncio.create_task(_delayed_put())

        else:
            err_msg = f"Failed after {payload.max_retries} retries: {exc}"
            await _update_task_status(payload.id, "error", result=err_msg)
            from api.services.notification_service import notification_service
            await notification_service.create(
                user_id=payload.user_id,
                type_="task_error",
                title="Falha na Tarefa",
                body=err_msg
            )
