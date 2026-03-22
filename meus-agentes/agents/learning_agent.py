"""
LearningAgent — transforma conteudo consumido em notas de aprendizado.
Modulo: Core
"""
from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.google import Gemini

from core.models import GROQ_PRIMARY, GEMINI_FALLBACK
from typing import Optional, List, Any


LEARNING_INSTRUCTIONS = [
    "Process the provided content (article, video transcript, or notes).",
    "Extract key concepts, insights, and actionable takeaways.",
    "Create a structured learning note with proper tags.",
    "Save to 'aprendizados/' in the vault.",
    "OBSIDIAN BEST PRACTICES:",
    "- Use #learning/{category} tags.",
    "- Cite sources clearly.",
]


def create_learning_agent(tools: Optional[List[Any]] = None) -> Agent:
    """Factory function do LearningAgent. Transforma conteudo em notas."""
    return Agent(
        name="LearningAgent",
        model=Groq(id=GROQ_PRIMARY),
        fallback_model=Gemini(id=GEMINI_FALLBACK),
        tools=tools or [],
        description="Transforms articles, videos, and annotations into structured learning notes.",
        instructions=LEARNING_INSTRUCTIONS,
        markdown=True,
        show_tool_calls=False,
    )
