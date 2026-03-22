# Ref: fase1-doc-tecnico-prompts-cursor.docx - Prompt 5 (SyncService)
"""SyncService — coordinates VaultWatcher + VaultIndexer and emits SSE events."""

import asyncio
import json
from typing import AsyncIterator

from agno.utils.log import logger

from api.vault.watcher import vault_watcher
from api.vault.indexer import vault_indexer


class SyncService:
    """Ties the watcher to the indexer and provides a SSE event queue."""

    def __init__(self) -> None:
        self._sync_events: asyncio.Queue = asyncio.Queue()

    async def _on_files_changed(self, paths: list[str]) -> None:
        """Called by VaultWatcher after debounce with changed file paths."""
        await self._sync_events.put(
            json.dumps({"type": "sync.started", "files": len(paths)})
        )
        count = await vault_indexer.reindex_files(paths)
        await self._sync_events.put(
            json.dumps(
                {
                    "type": "sync.done",
                    "indexed": count,
                    "total": vault_indexer.note_count,
                }
            )
        )

    def setup(self, vault_path: str) -> None:
        """Wire the watcher to the indexer callback."""
        vault_watcher._vault_path = vault_path
        vault_watcher.set_flush_callback(self._on_files_changed)

    async def sse_events(self) -> AsyncIterator[str]:
        """AsyncIterator that yields SSE-formatted sync events."""
        while True:
            event = await self._sync_events.get()
            yield f"data: {event}\n\n"


# Singleton
sync_service = SyncService()
