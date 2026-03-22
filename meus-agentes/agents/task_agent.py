from agno.agent import Agent
from agno.models.google import Gemini
from config.settings import settings

from typing import Optional, List, Any

def create_task_agent(tools: Optional[List[Any]] = None) -> Agent:
    """Task Agent: captures bugs, tasks, and ideas from natural language."""
    return Agent(
        name="Task Agent",
        model=Groq(id="llama-3.3-70b-versatile", api_key=settings.GROQ_API_KEY),
        tools=tools,
        description="Captures bugs, tasks, and ideas from natural language and classifies them.",
        instructions=[
            "Parse the user input to identify: bugs, tasks, or ideas.",
            "Classify each item with priority (high/medium/low) and category.",
            "Save structured items to 'projetos/tasks/' in the vault.",
            "OBSIDIAN BEST PRACTICES:",
            "- Use #task, #bug, or #idea tags.",
            "- Use checklists [ ] for tasks.",
        ],
        markdown=True,
    )
