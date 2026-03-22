# Ref: fase1-doc-tecnico-prompts-cursor.docx - Prompt 4 (TaskQueue)
"""TaskQueue — asyncio.Queue wrapper with worker lifecycle management."""

import asyncio
from typing import Optional

from api.queue.models import TaskPayload


class TaskQueue:
    """In-memory asyncio queue with N background worker tasks."""

    def __init__(self) -> None:
        self._queue: asyncio.Queue[TaskPayload] = asyncio.Queue()
        self._workers: list[asyncio.Task] = []

    async def enqueue(self, payload: TaskPayload) -> None:
        """Add a task to the queue. Worker picks it up automatically."""
        await self._queue.put(payload)

    async def start_workers(self, n: int = 3) -> None:
        """Spin up N concurrent worker tasks."""
        from api.queue.worker import task_worker_loop

        for i in range(n):
            task = asyncio.create_task(
                task_worker_loop(self._queue),
                name=f"task-worker-{i}",
            )
            self._workers.append(task)

    async def stop_workers(self) -> None:
        """Gracefully drain the queue, then cancel workers."""
        await self._queue.join()
        for worker in self._workers:
            worker.cancel()
        self._workers.clear()

    @property
    def size(self) -> int:
        """Current number of items waiting in the queue."""
        return self._queue.qsize()


# Singleton instance used by the whole application
task_queue = TaskQueue()
