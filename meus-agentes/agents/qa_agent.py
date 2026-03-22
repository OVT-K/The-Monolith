"""
QAAgent — responde perguntas usando exclusivamente o vault como fonte.
Modulo: Core
"""
from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.google import Gemini

from core.models import GROQ_PRIMARY, GEMINI_FALLBACK
from typing import Optional, List, Any


QA_INSTRUCTIONS = [
    "Search for answers in the Obsidian vault using `search_notes`.",
    "Always cite the specific note used as reference.",
    "If information is NOT in the vault, state clearly that you don't use external sources.",
    "Never fabricate information. If you cannot find the answer in the vault, say so.",
]


def create_qa_agent(tools: Optional[List[Any]] = None) -> Agent:
    """Factory function do QAAgent. Responde usando exclusivamente o vault."""
    return Agent(
        name="QAAgent",
        model=Groq(id=GROQ_PRIMARY),
        fallback_model=Gemini(id=GEMINI_FALLBACK),
        tools=tools or [],
        description="Responds to questions using exclusively the vault as knowledge source.",
        instructions=QA_INSTRUCTIONS,
        markdown=True,
        show_tool_calls=False,
    )
