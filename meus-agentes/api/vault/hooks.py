# Ref: fase2-core-plataforma.docx - Prompt 2 (Hooks)
"""Vault hooks — triggered after agent execution to auto-save contents and detect types."""

import logging
import asyncio
from datetime import datetime
from pathlib import Path

from config.settings import settings

logger = logging.getLogger(__name__)


def auto_save_hook(agent, run_response):
    """Saves the agent's turn to a daily chat log in the vault.
    
    This is an Agno framework hook that runs after a task/chat completes.
    """
    try:
        content = run_response.content if hasattr(run_response, "content") else str(run_response)
        if not content:
            return

        date_str = datetime.now().strftime("%Y-%m-%d")
        logs_dir = settings.VAULT_PATH / "chat-logs"
        logs_dir.mkdir(parents=True, exist_ok=True)
        
        agent_name = agent.name if hasattr(agent, "name") else "unknown"
        filepath = logs_dir / f"{date_str}-{agent_name}.md"
        
        # Append to the daily log
        with open(filepath, "a", encoding="utf-8") as f:
            time_str = datetime.now().strftime("%H:%M:%S")
            f.write(f"\n### {time_str}\n\n{content}\n")
            
        logger.info(f"[auto_save_hook] Appended response to {filepath}")
        
    except Exception as exc:
        logger.error(f"[auto_save_hook] Failed to auto-save: {exc}")


def detect_content_hook(agent, run_response):
    """(Placeholder) Detects content type (decision, research, bug) and routes to correct vault folder."""
    pass
