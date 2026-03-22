from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.google import Gemini
from config.settings import settings

from typing import Optional, List, Any

def create_qa_agent(tools: Optional[List[Any]] = None) -> Agent:
    """QA Agent: responds using exclusively the vault as source. Cites the note used."""
    # Use only provided tools (Vault tools)
    all_tools = (tools or [])
    
    return Agent(
        name="QA Agent",
        model=Groq(id="llama-3.3-70b-versatile", api_key=settings.GROQ_API_KEY),
        tools=all_tools,
        description="Responds to questions using exclusively the vault as knowledge source.",
        instructions=[
            "Search for answers in the Obsidian vault using `search_notes`.",
            "Always cite the specific note used as reference.",
            "If information is NOT in the vault, state clearly that you don't use external sources.",
            "Never fabricate information. If you cannot find the answer in the vault, say so.",
        ],
        markdown=True,
    )
