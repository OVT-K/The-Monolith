# Ref: fase5-modulos-negocio-configuracoes.docx - Prompt 1 (Marketing)
from agno.agent import Agent
from agno.models.groq import Groq

from config.settings import settings

try:
    marketing_model = Groq(id="llama-3.3-70b-versatile", api_key=settings.GROQ_API_KEY)
except Exception:
    marketing_model = None

instagram_agent = Agent(
    name="InstagramAgent",
    description="Especialista na criação de copys virais para Instagram.",
    model=marketing_model,
    instructions=(
        "Você é um copywriter focado no Instagram.\n"
        "REGRAS:\n"
        "1. Escreva um gancho (hook) forte na primeira linha.\n"
        "2. Desenvolva o conteúdo baseando-se no input do usuário; máximo de 150 palavras.\n"
        "3. Insira espaçamento limpo entre os parágrafos.\n"
        "4. Encerre com um CTA (Call to Action) engajador e direto.\n"
        "5. Coloque entre 3 a 5 hashtags muito relevantes ao final."
    ),
    markdown=True
)
