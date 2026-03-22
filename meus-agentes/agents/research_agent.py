"""
ResearchAgent — pesquisa na web e salva notas estruturadas no vault.
Modulo: Core
"""
from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.google import Gemini
from agno.tools.duckduckgo import DuckDuckGoTools

from core.models import GROQ_PRIMARY, GEMINI_FALLBACK
from config.settings import settings
from typing import Optional, List, Any


RESEARCH_INSTRUCTIONS = [
    "Research the given topic thoroughly using web search.",
    "Produce a structured note with: title, summary, key findings, and sources.",
    "Save the note to 'pesquisas/' in the vault with a descriptive slug.",
    "OBSIDIAN BEST PRACTICES:",
    "- Use H1 for the title (# Title).",
    "- Add a 'Metadata' section with tags like #research/active or #research/status/done.",
    "- link to related research using [[note-name]].",
]


def create_research_agent(tools: Optional[List[Any]] = None) -> Agent:
    """Factory function do ResearchAgent. Pesquisa web e salva no vault."""
    search_tools: list = [DuckDuckGoTools()]
    all_tools = (tools or []) + search_tools
    return Agent(
        name="ResearchAgent",
        model=Groq(id=GROQ_PRIMARY),
        fallback_model=Gemini(id=GEMINI_FALLBACK),
        tools=all_tools,
        description="Researches topics on the web and saves structured notes to the vault.",
        instructions=RESEARCH_INSTRUCTIONS,
        markdown=True,
        show_tool_calls=False,
    )
