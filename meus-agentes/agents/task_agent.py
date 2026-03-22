"""
TaskAgent — captura bugs, tarefas e ideias em linguagem natural.
Modulo: Core
"""
from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.google import Gemini

from core.models import GROQ_PRIMARY, GEMINI_FALLBACK
from typing import Optional, List, Any


TASK_INSTRUCTIONS = [
    "Parse the user input to identify: bugs, tasks, or ideas.",
    "Classify each item with priority (high/medium/low) and category.",
    "Save structured items to 'projetos/tasks/' in the vault.",
    "OBSIDIAN BEST PRACTICES:",
    "- Use #task, #bug, or #idea tags.",
    "- Use checklists [ ] for tasks.",
]


def create_task_agent(tools: Optional[List[Any]] = None) -> Agent:
    """Factory function do TaskAgent. Captura bugs, tarefas e ideias."""
    return Agent(
        name="TaskAgent",
        model=Groq(id=GROQ_PRIMARY),
        fallback_model=Gemini(id=GEMINI_FALLBACK),
        tools=tools or [],
        description="Captures bugs, tasks, and ideas from natural language and classifies them.",
        instructions=TASK_INSTRUCTIONS,
        markdown=True,
        show_tool_calls=False,
    )
