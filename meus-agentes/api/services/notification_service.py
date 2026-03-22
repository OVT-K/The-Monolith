# Ref: fase2-core-plataforma.docx - Prompt 4 (Notificacoes)
"""Notification service — handles creation, reading and SSE event distribution."""

import asyncio
import json
import uuid
from datetime import datetime, timezone

from api.services.db import get_workspace_db


class NotificationService:
    def __init__(self):
        # PubSub queues per user id for real-time SSE
        self._user_queues: dict[str, list[asyncio.Queue]] = {}

    def subscribe(self, user_id: str) -> asyncio.Queue:
        """Create a new queue for a specific user to listen to notifications."""
        q = asyncio.Queue()
        if user_id not in self._user_queues:
            self._user_queues[user_id] = []
        self._user_queues[user_id].append(q)
        return q

    def unsubscribe(self, user_id: str, q: asyncio.Queue) -> None:
        """Remove the queue from the user's broadcast list."""
        if user_id in self._user_queues and q in self._user_queues[user_id]:
            self._user_queues[user_id].remove(q)

    async def broadcast(self, user_id: str, data: dict) -> None:
        """Push a message to all active queues for the user."""
        queues = self._user_queues.get(user_id, [])
        for q in queues:
            await q.put(data)

    async def create(self, user_id: str, type_: str, title: str, body: str = "") -> dict:
        """Persist a new notification to the database and broadcast via SSE."""
        notif_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()
        
        db = await get_workspace_db()
        try:
            await db.execute(
                "INSERT INTO notifications (id, user_id, type, title, body, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (notif_id, user_id, type_, title, body, now)
            )
            await db.commit()
        finally:
            await db.close()

        notif = {
            "id": notif_id,
            "type": type_,
            "title": title,
            "body": body,
            "read": 0,
            "created_at": now
        }
        
        await self.broadcast(user_id, {"event": "notification.created", "data": notif})
        return notif

    async def get_unread(self, user_id: str, limit: int = 20) -> list[dict]:
        """Fetch unread notifications for a user."""
        db = await get_workspace_db()
        try:
            cursor = await db.execute(
                "SELECT id, type, title, body, read, created_at FROM notifications WHERE user_id = ? AND read = 0 ORDER BY created_at DESC LIMIT ?",
                (user_id, limit)
            )
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]
        finally:
            await db.close()

    async def mark_read(self, user_id: str, notif_id: str) -> None:
        """Mark a single notification as read."""
        db = await get_workspace_db()
        try:
            await db.execute(
                "UPDATE notifications SET read = 1 WHERE user_id = ? AND id = ?",
                (user_id, notif_id)
            )
            await db.commit()
        finally:
            await db.close()

    async def mark_all_read(self, user_id: str) -> None:
        """Mark all notifications as read for a user."""
        db = await get_workspace_db()
        try:
            await db.execute(
                "UPDATE notifications SET read = 1 WHERE user_id = ?",
                (user_id,)
            )
            await db.commit()
        finally:
            await db.close()


# Singleton
notification_service = NotificationService()
