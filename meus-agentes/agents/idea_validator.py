from agno.agent import Agent
from agno.models.groq import Groq

def create_idea_validator() -> Agent:
    """Idea Validator: evaluates ideas with RICE scoring."""
    return Agent(
        name="Idea Validator",
        model=Groq(id="llama-3.3-70b-versatile"),
        description="Evaluates ideas using RICE framework (Reach, Impact, Confidence, Effort).",
        instructions=[
            "Evaluate the given idea using RICE scoring (1-5 per criterion).",
            "Calculate total RICE score.",
            "Recommend: PURSUE, PAUSE, or DISCARD based on score.",
            "Provide brief justification for each criterion score.",
        ],
        markdown=True,
        show_tool_calls=True,
    )
