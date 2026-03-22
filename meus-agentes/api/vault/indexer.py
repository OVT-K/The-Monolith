# Ref: fase1-doc-tecnico-prompts-cursor.docx - Prompt 5 (VaultIndexer)
"""VaultIndexer — incremental LanceDB indexing of vault Markdown files."""

from pathlib import Path
from typing import Optional

from agno.utils.log import logger

from config.settings import settings


class VaultIndexer:
    """Manages LanceDB indexing of the vault.

    Uses text-based storage so it works with any Agno model config.
    Semantic search leverages the LanceDB full-text search feature.
    """

    def __init__(self) -> None:
        self._vault_path = Path(settings.VAULT_PATH)
        self._db_uri = settings.LANCEDB_URI
        self._table = None
        self._note_count: int = 0

    @property
    def note_count(self) -> int:
        """Number of indexed notes."""
        return self._note_count

    async def load(self, recreate: bool = False) -> None:
        """Load or rebuild the LanceDB index from vault .md files."""
        import lancedb

        logger.info(f"[indexer] Loading vault from {self._vault_path} → {self._db_uri}")

        db = lancedb.connect(self._db_uri)
        if recreate and "vault_notes" in db.table_names():
            db.drop_table("vault_notes")

        md_files = list(self._vault_path.rglob("*.md"))
        if not md_files:
            logger.info("[indexer] No .md files found in vault.")
            return

        records = []
        for f in md_files:
            try:
                content = f.read_text(encoding="utf-8")
                records.append(
                    {
                        "path": str(f.relative_to(self._vault_path)),
                        "content": content[:4000],  # clip for storage
                    }
                )
            except Exception as exc:
                logger.warning(f"[indexer] Could not read {f}: {exc}")

        if "vault_notes" in db.table_names():
            self._table = db.open_table("vault_notes")
            self._note_count = self._table.count_rows()
        else:
            self._table = db.create_table("vault_notes", records)
            self._note_count = len(records)

        logger.info(f"[indexer] Indexed {self._note_count} notes.")

    async def reindex_files(self, paths: list[str]) -> int:
        """Re-index specific files (incremental update)."""
        import lancedb

        if self._table is None:
            await self.load()
            return self._note_count

        count = 0
        for path_str in paths:
            p = Path(path_str)
            if not p.exists():
                await self.remove_file(path_str)
                continue
            try:
                content = p.read_text(encoding="utf-8")
                rel = str(p.relative_to(self._vault_path))
                # Delete old entry if exists, then insert
                self._table.delete(f"path = '{rel}'")
                self._table.add([{"path": rel, "content": content[:4000]}])
                count += 1
            except Exception as exc:
                logger.warning(f"[indexer] Reindex failed for {path_str}: {exc}")

        self._note_count = self._table.count_rows()
        logger.info(f"[indexer] Reindexed {count} file(s). Total: {self._note_count}")
        return count

    async def remove_file(self, path_str: str) -> None:
        """Remove a deleted file from the index."""
        if self._table is None:
            return
        try:
            p = Path(path_str)
            rel = str(p.relative_to(self._vault_path))
            self._table.delete(f"path = '{rel}'")
            logger.info(f"[indexer] Removed {rel} from index.")
        except Exception as exc:
            logger.warning(f"[indexer] Could not remove {path_str}: {exc}")

    async def search(self, query: str, limit: int = 10) -> list[dict]:
        """Full-text search across indexed vault notes."""
        if self._table is None:
            return []
        try:
            results = (
                self._table.search(query)
                .limit(limit)
                .to_list()
            )
            return [{"path": r["path"], "content": r["content"]} for r in results]
        except Exception as exc:
            logger.warning(f"[indexer] Search failed: {exc}")
            return []


# Singleton
vault_indexer = VaultIndexer()
