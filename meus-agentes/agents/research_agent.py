from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.tavily import TavilyTools
from config.settings import settings

from typing import Optional, List, Any

def create_research_agent(tools: Optional[List[Any]] = None) -> Agent:
    """Research Agent: searches the web and saves structured notes."""
    all_tools = (tools or []) + [DuckDuckGoTools(), TavilyTools(api_key=settings.TAVILY_API_KEY)]
    return Agent(
        name="Research Agent",
        model=Groq(id="llama-3.3-70b-versatile", api_key=settings.GROQ_API_KEY),
        tools=all_tools,
        description="Researches topics on the web and saves structured notes to the vault.",
        instructions=[
            "Research the given topic thoroughly using web search.",
            "Produce a structured note with: title, summary, key findings, and sources.",
            "Save the note to 'pesquisas/' in the vault with a descriptive slug.",
            "OBSIDIAN BEST PRACTICES:",
            "- Use H1 for the title (# Title).",
            "- Add a 'Metadata' section with tags like #research/active or #research/status/done.",
            "- link to related research using [[note-name]].",
        ],
        markdown=True,
    )
