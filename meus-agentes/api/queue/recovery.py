# Ref: fase1-doc-tecnico-prompts-cursor.docx - Prompt 4 (startup_recovery)
"""Recovery — re-enqueues orphaned tasks (status=running) at startup."""

from agno.utils.log import logger

from api.services.db import get_workspace_db
from api.queue.models import TaskPayload


async def startup_recovery() -> None:
    """Find tasks stuck in 'running' at startup and put them back in the queue.

    This handles the case where the server restarted mid-execution.
    """
    from api.queue.queue import task_queue

    db = await get_workspace_db()
    try:
        cursor = await db.execute(
            "SELECT id, user_id, agent, description FROM tasks WHERE status = 'running'"
        )
        orphans = await cursor.fetchall()
    finally:
        await db.close()

    if not orphans:
        logger.info("[recovery] No orphaned tasks found.")
        return

    for row in orphans:
        payload = TaskPayload(
            id=row["id"],
            user_id=row["user_id"],
            agent=row["agent"],
            message=row["description"],
            retry_count=1,  # already attempted once
        )
        await task_queue.enqueue(payload)
        logger.info(f"[recovery] Re-enqueued orphaned task {row['id']} (agent={row['agent']})")

    logger.info(f"[recovery] Re-enqueued {len(orphans)} orphaned task(s).")
