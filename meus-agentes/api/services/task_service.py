# Ref: fase2-core-plataforma.docx - Prompt 3 (Kanban)
"""Task service — Kanban CRUD, SSE broadcast and Queue integration."""

import asyncio
import json
import uuid
from datetime import datetime, timezone
from pydantic import BaseModel

from api.services.db import get_workspace_db
from api.queue.queue import task_queue
from api.queue.models import TaskPayload


class TaskCreate(BaseModel):
    agent: str
    title: str
    message: str = ""
    project: str = ""
    priority: str = "medium"


class TaskUpdateAgent(BaseModel):
    agent: str


class TaskService:
    def __init__(self):
        # PubSub queues per user id for real-time Kanban SSE
        self._user_queues: dict[str, list[asyncio.Queue]] = {}

    def subscribe(self, user_id: str) -> asyncio.Queue:
        q = asyncio.Queue()
        if user_id not in self._user_queues:
            self._user_queues[user_id] = []
        self._user_queues[user_id].append(q)
        return q

    def unsubscribe(self, user_id: str, q: asyncio.Queue) -> None:
        if user_id in self._user_queues and q in self._user_queues[user_id]:
            self._user_queues[user_id].remove(q)

    async def broadcast(self, user_id: str, event_name: str, payload: dict) -> None:
        queues = self._user_queues.get(user_id, [])
        for q in queues:
            await q.put({"event": event_name, "data": payload})

    async def get_all_tasks(self, user_id: str, agent: str = None) -> list[dict]:
        db = await get_workspace_db()
        try:
            if agent:
                cursor = await db.execute(
                    "SELECT * FROM tasks WHERE user_id = ? AND agent = ? ORDER BY updated_at DESC",
                    (user_id, agent)
                )
            else:
                cursor = await db.execute(
                    "SELECT * FROM tasks WHERE user_id = ? ORDER BY updated_at DESC",
                    (user_id,)
                )
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]
        finally:
            await db.close()

    async def create_task(self, user_id: str, task: TaskCreate) -> dict:
        task_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()
        db = await get_workspace_db()
        try:
            await db.execute(
                "INSERT INTO tasks (id, user_id, agent, title, description, project, priority, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)",
                (task_id, user_id, task.agent, task.title, task.message, task.project, task.priority, now, now)
            )
            await db.commit()
        finally:
            await db.close()

        # Enqueue for processing
        payload = TaskPayload(
            id=task_id,
            user_id=user_id,
            agent=task.agent,
            message=task.title + "\n" + task.message,
        )
        await task_queue.enqueue(payload)

        # Build dict response
        task_dict = {
            "id": task_id, "agent": task.agent, "title": task.title, "status": "pending"
        }
        await self.broadcast(user_id, "task.created", task_dict)
        return task_dict

    async def update_agent(self, user_id: str, task_id: str, new_agent: str) -> None:
        now = datetime.now(timezone.utc).isoformat()
        db = await get_workspace_db()
        try:
            await db.execute(
                "UPDATE tasks SET agent = ?, updated_at = ? WHERE id = ? AND user_id = ?",
                (new_agent, now, task_id, user_id)
            )
            await db.commit()
        finally:
            await db.close()

        await self.broadcast(user_id, "task.updated", {"id": task_id, "agent": new_agent})


# Singleton
task_service = TaskService()
