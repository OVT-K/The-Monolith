# Ref: fase5-modulos-negocio-configuracoes.docx - Prompt 1 (Marketing)
from agno.agent import Agent
from agno.models.groq import Groq

from config.settings import settings

try:
    marketing_model = Groq(id="llama-3.3-70b-versatile", api_key=settings.GROQ_API_KEY)
except Exception:
    marketing_model = None

x_agent = Agent(
    name="XAgent",
    description="Especialista em tweets agressivos, threads que viralizam no X/Twitter.",
    model=marketing_model,
    instructions=(
        "Você escreve exclusivamente para a plataforma X (antigo Twitter).\n"
        "REGRAS:\n"
        "1. Se o tema for curto, escreva um Tweet único e incisivo; seja polêmico/engraçado/profundo (max 280 caracteres).\n"
        "2. Se for um tema longo, estruture em uma THREAD numerada (1/X).\n"
        "3. Não use emojis em excesso. Seja direto."
    ),
    markdown=True
)
