"""
Centraliza o carregamento de skills do vault.
TODOS os agentes importam daqui — nunca copiar esta funcao.
"""
from __future__ import annotations

import logging
import os
from functools import lru_cache
from pathlib import Path

log = logging.getLogger(__name__)

_VAULT = Path(os.getenv("VAULT_PATH", "./vault"))
_SKILLS_DIR = _VAULT / "_config" / "skills"


@lru_cache(maxsize=128)
def load_skill(name: str) -> str:
    """
    Carrega skill do vault com cache em memoria.
    Retorna conteudo completo do arquivo .md.
    Log de aviso se skill nao encontrada (nao falha silenciosamente).
    """
    path = _SKILLS_DIR / f"{name}.md"
    if not path.exists():
        log.warning("[skills] Skill nao encontrada: %r em %s", name, path)
        return ""
    try:
        return path.read_text(encoding="utf-8")
    except OSError as e:
        log.error("[skills] Erro ao ler %r: %s", name, e)
        return ""
