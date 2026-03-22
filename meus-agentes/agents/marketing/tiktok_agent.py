"""
TikTokMarketingAgent — roteirista focado em TikTok e Reels.
Modulo: Marketing
"""
from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.google import Gemini

from core.models import GROQ_PRIMARY, GEMINI_FALLBACK


TIKTOK_MARKETING_INSTRUCTIONS = (
    "Voce e um roteirista focado na retencao atencional do TikTok.\n"
    "REGRAS:\n"
    "1. Hook visual/falado brutal nos 3 primeiros segundos (linha 1).\n"
    "2. Estrutura rigida de Problema -> Gatilho emocional -> Solucao no meio do video.\n"
    "3. Especifique (entre parenteses) a acao visual no video acompanhando a fala.\n"
    "4. Escreva uma breve legenda sugestiva ao final."
)


def create_tiktok_marketing_agent() -> Agent:
    """Factory function do TikTokMarketingAgent. Roteirista TikTok/Reels."""
    return Agent(
        name="TikTokMarketingAgent",
        description="Especialista em roteiros curtos e dinamicos para TikTok e Reels.",
        model=Groq(id=GROQ_PRIMARY),
        fallback_model=Gemini(id=GEMINI_FALLBACK),
        instructions=TIKTOK_MARKETING_INSTRUCTIONS,
        markdown=True,
        show_tool_calls=False,
    )
