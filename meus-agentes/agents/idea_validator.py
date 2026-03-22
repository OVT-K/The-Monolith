"""
IdeaValidatorAgent — avalia ideias com score RICE.
Modulo: Core
"""
from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.google import Gemini

from core.models import GROQ_PRIMARY, GEMINI_FALLBACK


IDEA_VALIDATOR_INSTRUCTIONS = [
    "Evaluate the given idea using RICE scoring (1-5 per criterion).",
    "Calculate total RICE score.",
    "Recommend: PURSUE, PAUSE, or DISCARD based on score.",
    "Provide brief justification for each criterion score.",
]


def create_idea_validator() -> Agent:
    """Factory function do IdeaValidatorAgent. Avalia ideias com RICE."""
    return Agent(
        name="IdeaValidatorAgent",
        model=Groq(id=GROQ_PRIMARY),
        fallback_model=Gemini(id=GEMINI_FALLBACK),
        description="Evaluates ideas using RICE framework (Reach, Impact, Confidence, Effort).",
        instructions=IDEA_VALIDATOR_INSTRUCTIONS,
        markdown=True,
        show_tool_calls=False,
    )
