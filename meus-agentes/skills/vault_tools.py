import os
from pathlib import Path
from typing import Optional
from agno.utils.log import logger

class VaultTools:
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        if not self.vault_path.exists():
            self.vault_path.mkdir(parents=True, exist_ok=True)

    def search_notes(self, query: str) -> str:
        """Search notes in the vault by filename or content.
        :param query: The search term.
        :return: A list of matching note paths.
        """
        results = []
        for md_file in self.vault_path.rglob("*.md"):
            rel_path = md_file.relative_to(self.vault_path)
            if query.lower() in md_file.name.lower():
                results.append(f"- {rel_path}")
            else:
                try:
                    content = md_file.read_text(encoding="utf-8")
                    if query.lower() in content.lower():
                        results.append(f"- {rel_path} (content match)")
                except Exception:
                    continue
        
        if not results:
            return "No notes found matching the query."
        return "\n".join(results[:20])

    def read_note(self, relative_path: str) -> str:
        """Read the content of a specific note from the vault.
        
        Args:
            relative_path (str): The path to the note relative to the vault root.
            
        Returns:
            str: The content of the note.
        """
        note_path = self.vault_path / relative_path
        if not note_path.exists():
            return f"Error: Note not found at {relative_path}"
        
        try:
            return note_path.read_text(encoding="utf-8")
        except Exception as e:
            return f"Error reading note: {e}"

    def write_note(self, relative_path: str, content: str, overwrite: bool = False) -> str:
        """Write content to a note in the vault.
        
        Args:
            relative_path (str): The path to the note relative to the vault root (e.g., 'pesquisas/ai_trends.md').
            content (str): The markdown content to write.
            overwrite (bool): Whether to overwrite if the file exists.
            
        Returns:
            str: Success or error message.
        """
        if not relative_path.endswith(".md"):
            relative_path += ".md"
            
        note_path = self.vault_path / relative_path
        
        if note_path.exists() and not overwrite:
            return f"Error: Note already exists at {relative_path}. Use overwrite=True to replace it."
        
        try:
            note_path.parent.mkdir(parents=True, exist_ok=True)
            note_path.write_text(content, encoding="utf-8")
            return f"Successfully wrote note to {relative_path}"
        except Exception as e:
            return f"Error writing note: {e}"

    def list_recent_notes(self, days: int = 7) -> str:
        """List notes modified in the last N days.
        
        Args:
            days (int): Number of days to look back.
            
        Returns:
            str: List of recent notes.
        """
        import time
        now = time.time()
        results = []
        for md_file in self.vault_path.rglob("*.md"):
            mtime = md_file.stat().st_mtime
            if (now - mtime) < (days * 86400):
                rel_path = md_file.relative_to(self.vault_path)
                results.append(f"- {rel_path}")
        
        if not results:
            return f"No notes modified in the last {days} days."
        return "\n".join(results[:30])
