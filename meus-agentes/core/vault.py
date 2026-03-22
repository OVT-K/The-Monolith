"""Helpers centralizados para leitura e escrita no vault Obsidian."""
from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

_VAULT = Path(os.getenv("VAULT_PATH", "./vault"))


def vault_read(path: str, default: str = "") -> str:
    """Le arquivo do vault. Retorna default se nao existir."""
    f = _VAULT / path
    return f.read_text(encoding="utf-8") if f.exists() else default


def vault_write(path: str, content: str, overwrite: bool = True) -> str:
    """Escreve arquivo no vault com mkdir automatico."""
    full = _VAULT / path
    full.parent.mkdir(parents=True, exist_ok=True)
    if full.exists() and not overwrite:
        return f"AVISO: {path} ja existe. Use overwrite=True para sobrescrever."
    full.write_text(content, encoding="utf-8")
    return f"Salvo em vault/{path}"


def vault_append_today(folder: str, content: str, module: str = "") -> str:
    """Adiciona entrada timestamped no arquivo do dia atual."""
    today = datetime.now().strftime("%Y-%m-%d")
    time = datetime.now().strftime("%H:%M")
    path = _VAULT / folder / f"{today}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = f"\n## {time}\n{content}\n"
    header = f"# {today}" + (f" — {module}" if module else "") + "\n"
    existing = path.read_text(encoding="utf-8") if path.exists() else header
    path.write_text(existing + entry, encoding="utf-8")
    return f"Adicionado em vault/{folder}/{today}.md"
