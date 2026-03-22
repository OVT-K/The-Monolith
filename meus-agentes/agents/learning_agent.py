from agno.agent import Agent
from agno.models.google import Gemini
from config.settings import settings

from typing import Optional, List, Any

def create_learning_agent(tools: Optional[List[Any]] = None) -> Agent:
    """Learning Agent: transforms consumed content into learning notes."""
    return Agent(
        name="Learning Agent",
        model=Groq(id="llama-3.3-70b-versatile", api_key=settings.GROQ_API_KEY),
        tools=tools,
        description="Transforms articles, videos, and annotations into structured learning notes.",
        instructions=[
            "Process the provided content (article, video transcript, or notes).",
            "Extract key concepts, insights, and actionable takeaways.",
            "Create a structured learning note with proper tags.",
            "Save to 'aprendizados/' in the vault.",
            "OBSIDIAN BEST PRACTICES:",
            "- Use #learning/{category} tags.",
            "- Cite sources clearly.",
        ],
        markdown=True,
    )
