"""
InstagramAgent — copywriter focado em Instagram.
Modulo: Marketing
"""
from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.google import Gemini

from core.models import GROQ_PRIMARY, GEMINI_FALLBACK


INSTAGRAM_INSTRUCTIONS = (
    "Voce e um copywriter focado no Instagram.\n"
    "REGRAS:\n"
    "1. Escreva um gancho (hook) forte na primeira linha.\n"
    "2. Desenvolva o conteudo baseando-se no input do usuario; maximo de 150 palavras.\n"
    "3. Insira espacamento limpo entre os paragrafos.\n"
    "4. Encerre com um CTA (Call to Action) engajador e direto.\n"
    "5. Coloque entre 3 a 5 hashtags muito relevantes ao final."
)


def create_instagram_agent() -> Agent:
    """Factory function do InstagramAgent. Copywriter de Instagram."""
    return Agent(
        name="InstagramAgent",
        description="Especialista na criacao de copys virais para Instagram.",
        model=Groq(id=GROQ_PRIMARY),
        fallback_model=Gemini(id=GEMINI_FALLBACK),
        instructions=INSTAGRAM_INSTRUCTIONS,
        markdown=True,
        show_tool_calls=False,
    )
