from agno.agent import Agent
from agno.models.groq import Groq

def create_roadmap_agent() -> Agent:
    """Roadmap Agent: reads vault and generates prioritized roadmap."""
    return Agent(
        name="Roadmap Agent",
        model=Groq(id="llama-3.3-70b-versatile"),
        description="Reads the vault (ideas, bugs, inbox) and generates a prioritized roadmap.",
        instructions=[
            "Read ideas, bugs, and inbox from the vault.",
            "Prioritize items into 3 horizons: Now (2 weeks), Next (1 month), Later (backlog).",
            "Use RICE scoring for prioritization.",
            "Output a structured roadmap.",
        ],
        markdown=True,
        show_tool_calls=True,
    )
