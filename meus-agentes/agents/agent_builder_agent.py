"""
AgentBuilderAgent — meta-agente que cria outros agentes via conversa natural.
Modulo: Core (Agent Factory)
"""
from pathlib import Path

from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.google import Gemini

from core.models import GROQ_PRIMARY, GEMINI_FALLBACK


def generate_agent_code(name: str, description: str, tools_list: list, instructions: str) -> str:
    """Generates the source code for an Agent based on the current template standard."""
    tools_str = ", ".join(tools_list) if tools_list else ""
    code = f'"""{description}"""\n\n'
    code += "from agno.agent import Agent\n"
    code += "from agno.models.groq import Groq\n"
    code += "from agno.models.google import Gemini\n"
    code += "from core.models import GROQ_PRIMARY, GEMINI_FALLBACK\n\n"
    snake = name.lower().replace(" ", "_")
    code += f"def create_{snake}_agent() -> Agent:\n"
    code += f'    """Factory function do {name}Agent."""\n'
    code += "    return Agent(\n"
    code += f'        name="{name}Agent",\n'
    code += f'        description="{description}",\n'
    code += "        model=Groq(id=GROQ_PRIMARY),\n"
    code += "        fallback_model=Gemini(id=GEMINI_FALLBACK),\n"
    code += f"        tools=[{tools_str}],\n"
    code += f'        instructions="{instructions}",\n'
    code += "        markdown=True,\n"
    code += "        show_tool_calls=False,\n"
    code += "    )\n"
    return code


def save_agent_to_project(code: str, filename: str) -> str:
    """Saves the generated string code into the agents/ directory."""
    if not filename.endswith(".py"):
        filename += ".py"
    agents_dir = Path(__file__).parent
    target_path = agents_dir / filename
    try:
        target_path.write_text(code, encoding="utf-8")
        return f"Success: Saved to {target_path}"
    except Exception as e:
        return f"ERRO[{type(e).__name__}]: {e}"


AGENT_BUILDER_INSTRUCTIONS = (
    "You are the platform's Agent Builder. Your goal is to help the user create new AI Agents "
    "perfectly compliant with the platform's codebase.\n"
    "1. Understand the user's requirements.\n"
    "2. Suggest what tools the new agent might need.\n"
    "3. Explicitly call `generate_agent_code` tool to generate the code block, then show it to the user.\n"
    "4. When the user approves, or requests to save, use `save_agent_to_project` to write the `.py` to disk."
)


def create_agent_builder_agent() -> Agent:
    """Factory function do AgentBuilderAgent. Meta-agente criador."""
    return Agent(
        name="AgentBuilderAgent",
        description="Meta-agent designed to construct other agents by writing standardized Python code.",
        model=Groq(id=GROQ_PRIMARY),
        fallback_model=Gemini(id=GEMINI_FALLBACK),
        tools=[generate_agent_code, save_agent_to_project],
        instructions=AGENT_BUILDER_INSTRUCTIONS,
        markdown=True,
        show_tool_calls=False,
    )
