"""
RoadmapAgent — le vault e gera roadmap priorizado em 3 horizontes.
Modulo: Core
"""
from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.google import Gemini

from core.models import GROQ_PRIMARY, GEMINI_FALLBACK


ROADMAP_INSTRUCTIONS = [
    "Read ideas, bugs, and inbox from the vault.",
    "Prioritize items into 3 horizons: Now (2 weeks), Next (1 month), Later (backlog).",
    "Use RICE scoring for prioritization.",
    "Output a structured roadmap.",
]


def create_roadmap_agent() -> Agent:
    """Factory function do RoadmapAgent. Gera roadmap priorizado."""
    return Agent(
        name="RoadmapAgent",
        model=Groq(id=GROQ_PRIMARY),
        fallback_model=Gemini(id=GEMINI_FALLBACK),
        description="Reads the vault (ideas, bugs, inbox) and generates a prioritized roadmap.",
        instructions=ROADMAP_INSTRUCTIONS,
        markdown=True,
        show_tool_calls=False,
    )
