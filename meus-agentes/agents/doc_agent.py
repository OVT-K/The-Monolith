"""
DocAgent — documenta sessoes de desenvolvimento automaticamente.
Modulo: Core
"""
from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.google import Gemini

from core.models import GROQ_PRIMARY, GEMINI_FALLBACK
from typing import Optional, List, Any


DOC_INSTRUCTIONS = [
    "Document the current development session.",
    "Create a structured log with: date, decisions made, code changes, and next steps.",
    "Save to 'projetos/logs/' in the vault using the format ProjectName_Date.",
    "OBSIDIAN BEST PRACTICES:",
    "- Use #log and #project/{name} tags.",
    "- reference other notes using [[linked-note]].",
]


def create_doc_agent(tools: Optional[List[Any]] = None) -> Agent:
    """Factory function do DocAgent. Documenta sessoes de dev."""
    return Agent(
        name="DocAgent",
        model=Groq(id=GROQ_PRIMARY),
        fallback_model=Gemini(id=GEMINI_FALLBACK),
        tools=tools or [],
        description="Documents development sessions, creating logs in the vault.",
        instructions=DOC_INSTRUCTIONS,
        markdown=True,
        show_tool_calls=False,
    )
