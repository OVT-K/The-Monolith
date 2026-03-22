# Ref: fase4-conhecimento-integracoes-factories.docx - Prompt 3 (Agent Factory)
from pathlib import Path
from agno.agent import Agent
from agno.models.groq import Groq

from config.settings import settings

# In cases of fallback or default we use Groq (llama-3.3-70b-versatile is good for code)
try:
    builder_model = Groq(id="llama-3.3-70b-versatile", api_key=settings.GROQ_API_KEY)
except Exception:
    # simple fallback if running tests without keys
    builder_model = None

# Tools for the meta agent
def generate_agent_code(name: str, description: str, tools_list: list, instructions: str) -> str:
    """Generates the source code for an Agent based on the current template standard."""
    tools_str = ", ".join(tools_list) if tools_list else ""
    code = f'"""{description}"""\n\n'
    code += 'from agno.agent import Agent\n'
    code += 'from config.settings import settings\n'
    # Default model import (assuming we standardise Groq)
    code += 'from agno.models.groq import Groq\n\n'
    
    code += f'{name.lower()}_agent = Agent(\n'
    code += f'    name="{name}",\n'
    code += f'    description="{description}",\n'
    code += f'    model=Groq(id="llama-3.3-70b-versatile", api_key=settings.GROQ_API_KEY),\n'
    code += f'    tools=[{tools_str}],\n'
    code += f'    instructions="{instructions}",\n'
    code += '    markdown=True\n'
    code += ')\n'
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
        return f"Error saving file: {str(e)}"

# The Meta Agent
agent_builder_agent = Agent(
    name="AgentBuilder",
    description="I am a meta-agent designed to construct other agents by writing standardized Python code.",
    model=builder_model,
    tools=[generate_agent_code, save_agent_to_project],
    instructions=(
        "You are the platform's Agent Builder. Your goal is to help the user create new AI Agents perfectly compliant with the platform's codebase.\n"
        "1. Understand the user's requirements.\n"
        "2. Suggest what tools the new agent might need.\n"
        "3. Explicitly call `generate_agent_code` tool to generate the code block, then show it to the user.\n"
        "4. When the user approves, or requests to save, use `save_agent_to_project` to write the `.py` to disk."
    ),
    markdown=True
)
