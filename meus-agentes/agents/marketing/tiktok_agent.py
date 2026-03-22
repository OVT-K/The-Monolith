# Ref: fase5-modulos-negocio-configuracoes.docx - Prompt 1 (Marketing)
from agno.agent import Agent
from agno.models.groq import Groq

from config.settings import settings

try:
    marketing_model = Groq(id="llama-3.3-70b-versatile", api_key=settings.GROQ_API_KEY)
except Exception:
    marketing_model = None

tiktok_agent = Agent(
    name="TikTokAgent",
    description="Especialista em roteiros curtos e dinâmicos para TikTok e Reels.",
    model=marketing_model,
    instructions=(
        "Você é um roteirista focado na retenção atencional do TikTok.\n"
        "REGRAS:\n"
        "1. Hook visual/falado brutal nos 3 primeiros segundos (linha 1).\n"
        "2. Estrutura rígida de Problema -> Gatilho emocional -> Solução no meio do vídeo.\n"
        "3. Especifique (entre parênteses) a ação visual no vídeo acompanhando a fala.\n"
        "4. Escreva uma breve legenda sugestiva ao final."
    ),
    markdown=True
)
