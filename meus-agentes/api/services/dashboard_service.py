# Ref: fase2-core-plataforma.docx - Prompt 1 (Dashboard Service)
"""Dashboard service — data aggregated for the UI."""

import datetime
from api.services.db import get_workspace_db
from agent_factory import all_agents
from api.vault.indexer import vault_indexer


async def get_dashboard_stats(user_id: str) -> dict:
    """Return high-level counts for the dashboard stats."""
    db = await get_workspace_db()
    try:
        # tasks_today
        today_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
        cursor = await db.execute(
            "SELECT COUNT(*) FROM tasks WHERE user_id = ? AND created_at >= ?",
            (user_id, today_str)
        )
        tasks_today = (await cursor.fetchone())[0]

        # tasks_done
        cursor = await db.execute(
            "SELECT COUNT(*) FROM tasks WHERE user_id = ? AND status = 'done'",
            (user_id,)
        )
        tasks_done = (await cursor.fetchone())[0]

        # next_milestone (placeholder)
        next_milestone = "Lançamento v1.0"
        
    finally:
        await db.close()

    agents = all_agents()
    
    return {
        "agents_active": len(agents),
        "tasks_today": tasks_today,
        "tasks_done": tasks_done,
        "notes_count": vault_indexer.note_count,
        "next_milestone": next_milestone,
    }


async def get_active_agents(user_id: str) -> list[dict]:
    """Return list of available agents with basic status."""
    agents = all_agents()
    result = []
    # Real app would check active status, here all loaded agents are 'online'
    for name, agent in agents.items():
        result.append({
            "name": name,
            "status": "online",
            "color": "primary" if name in ["qa", "research", "doc"] else "tertiary"
        })
    return result


async def get_recent_tasks(user_id: str, limit: int = 10) -> list[dict]:
    """Return the most recently updated tasks."""
    db = await get_workspace_db()
    try:
        cursor = await db.execute(
            "SELECT id, title, status, agent, updated_at FROM tasks WHERE user_id = ? ORDER BY updated_at DESC LIMIT ?",
            (user_id, limit)
        )
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]
    finally:
        await db.close()


async def get_recent_workflows(user_id: str, limit: int = 5) -> list[dict]:
    """Return recent workflows with status."""
    db = await get_workspace_db()
    try:
        cursor = await db.execute(
            "SELECT id, name, status, last_run FROM workflows WHERE user_id = ? ORDER BY last_run DESC NULLS LAST LIMIT ?",
            (user_id, limit)
        )
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]
    finally:
        await db.close()
