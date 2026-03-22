from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.google import Gemini
from config.settings import settings
from typing import Optional, List, Any

def create_fundamental_analyst_agent(tools: Optional[List[Any]] = None) -> Agent:
    """Fundamental Analyst Agent - Generated Stub"""
    return Agent(
        name="Fundamental Analyst Agent",
        model=Groq(id="llama-3.3-70b-versatile", api_key=settings.GROQ_API_KEY),
        fallback_model=Gemini(id="gemini-2.0-flash", api_key=settings.GEMINI_API_KEY),
        tools=tools or [],
        description="Agente do modulo trading auto-gerado via arquitetura.",
        instructions=[
            "Você é o Fundamental Analyst Agent.",
            "Responda utilizando o Vault como fonte primordial de verdade quando aplicável."
        ],
        markdown=True,
    )
