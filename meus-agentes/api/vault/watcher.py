# Ref: fase1-doc-tecnico-prompts-cursor.docx - Prompt 5 (VaultWatcher + debounce)
"""VaultWatcher — watchdog-based file monitor with 2-second debounce."""

import asyncio
import threading
from pathlib import Path
from typing import Callable, Optional

from watchdog.events import FileSystemEventHandler, FileSystemEvent
from watchdog.observers import Observer

from agno.utils.log import logger


_IGNORED_DIRS = {".obsidian", "_attachments", ".git"}


class _VaultEventHandler(FileSystemEventHandler):
    """Handles watchdog filesystem events and forwards .md changes to the watcher."""

    def __init__(self, on_change: Callable[[str], None]) -> None:
        super().__init__()
        self._on_change = on_change

    def _is_relevant(self, path: str) -> bool:
        p = Path(path)
        if not path.endswith(".md"):
            return False
        for part in p.parts:
            if part in _IGNORED_DIRS:
                return False
        return True

    def on_modified(self, event: FileSystemEvent) -> None:
        if not event.is_directory and self._is_relevant(event.src_path):
            self._on_change(event.src_path)

    def on_created(self, event: FileSystemEvent) -> None:
        if not event.is_directory and self._is_relevant(event.src_path):
            self._on_change(event.src_path)

    def on_deleted(self, event: FileSystemEvent) -> None:
        if not event.is_directory and self._is_relevant(event.src_path):
            self._on_change(event.src_path)


class VaultWatcher:
    """Monitors vault directory and triggers incremental reindexing with debounce."""

    DEBOUNCE_SECONDS = 2.0

    def __init__(self, vault_path: str) -> None:
        self._vault_path = vault_path
        self._observer: Optional[Observer] = None
        self._pending_files: set[str] = set()
        self._debounce_task: Optional[asyncio.Task] = None
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._on_flush: Optional[Callable[[list[str]], None]] = None

    def set_flush_callback(self, callback: Callable[[list[str]], None]) -> None:
        """Set the callback invoked after debounce with the list of changed files."""
        self._on_flush = callback

    def start(self) -> None:
        """Start the watchdog observer thread."""
        self._loop = asyncio.get_event_loop()
        handler = _VaultEventHandler(self._on_file_change)
        self._observer = Observer()
        self._observer.schedule(handler, self._vault_path, recursive=True)
        self._observer.start()
        logger.info(f"[vault-watcher] Watching {self._vault_path}")

    def stop(self) -> None:
        """Stop the observer thread gracefully."""
        if self._observer:
            self._observer.stop()
            self._observer.join()
            self._observer = None
        logger.info("[vault-watcher] Stopped.")

    def _on_file_change(self, path: str) -> None:
        """Called from watchdog thread — schedules/resets debounce on the asyncio loop."""
        self._pending_files.add(path)
        if self._loop and self._loop.is_running():
            asyncio.run_coroutine_threadsafe(self._reschedule_debounce(), self._loop)

    async def _reschedule_debounce(self) -> None:
        if self._debounce_task and not self._debounce_task.done():
            self._debounce_task.cancel()
        self._debounce_task = asyncio.create_task(self._flush_after_debounce())

    async def _flush_after_debounce(self) -> None:
        await asyncio.sleep(self.DEBOUNCE_SECONDS)
        if not self._pending_files:
            return
        files = list(self._pending_files)
        self._pending_files.clear()
        logger.info(f"[vault-watcher] Debounce flush: {len(files)} file(s) changed.")
        if self._on_flush:
            await asyncio.get_event_loop().run_in_executor(None, lambda: None)
            if asyncio.iscoroutinefunction(self._on_flush):
                await self._on_flush(files)
            else:
                self._on_flush(files)


# Singleton
vault_watcher = VaultWatcher("")  # path configured at startup
