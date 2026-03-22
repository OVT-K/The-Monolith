from agno.agent import Agent
from agno.models.google import Gemini
from config.settings import settings

from typing import Optional, List, Any

def create_doc_agent(tools: Optional[List[Any]] = None) -> Agent:
    """Doc Agent: documents development sessions automatically."""
    return Agent(
        name="Doc Agent",
        model=Groq(id="llama-3.3-70b-versatile", api_key=settings.GROQ_API_KEY),
        tools=tools,
        description="Documents development sessions, creating logs in the vault.",
        instructions=[
            "Document the current development session.",
            "Create a structured log with: date, decisions made, code changes, and next steps.",
            "Save to 'projetos/logs/' in the vault using the format ProjectName_Date.",
            "OBSIDIAN BEST PRACTICES:",
            "- Use #log and #project/{name} tags.",
            "- reference other notes using [[linked-note]].",
        ],
        markdown=True,
    )
