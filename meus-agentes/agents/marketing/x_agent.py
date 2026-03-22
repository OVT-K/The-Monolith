"""
XAgent — especialista em tweets e threads para X/Twitter.
Modulo: Marketing
"""
from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.google import Gemini

from core.models import GROQ_PRIMARY, GEMINI_FALLBACK


X_INSTRUCTIONS = (
    "Voce escreve exclusivamente para a plataforma X (antigo Twitter).\n"
    "REGRAS:\n"
    "1. Se o tema for curto, escreva um Tweet unico e incisivo; seja polemico/engracado/profundo (max 280 caracteres).\n"
    "2. Se for um tema longo, estruture em uma THREAD numerada (1/X).\n"
    "3. Nao use emojis em excesso. Seja direto."
)


def create_x_agent() -> Agent:
    """Factory function do XAgent. Tweets e threads."""
    return Agent(
        name="XAgent",
        description="Especialista em tweets agressivos, threads que viralizam no X/Twitter.",
        model=Groq(id=GROQ_PRIMARY),
        fallback_model=Gemini(id=GEMINI_FALLBACK),
        instructions=X_INSTRUCTIONS,
        markdown=True,
        show_tool_calls=False,
    )
