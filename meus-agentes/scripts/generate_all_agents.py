import os
import re
from pathlib import Path

TXT_DIR = Path(r"C:\Users\u\Desktop\Antigravity projects\04 - Web\Plataformas\The Monolith\txt_docs")
AGENTS_DIR = Path(r"C:\Users\u\Desktop\Antigravity projects\04 - Web\Plataformas\The Monolith\meus-agentes\agents")

MODULE_MAP = {
    "council-tecnico-completo.docx.txt": "council",
    "news-intelligence-tecnico-completo.docx.txt": "news",
    "revenue-intelligence-tecnico-completo.docx.txt": "revenue",
    "techresearch-intelligence-tecnico-completo.docx.txt": "techresearch",
    "tiktok-studio-tecnico-completo.docx.txt": "tiktok",
    "trading-intelligence-tecnico-completo.docx.txt": "trading",
    "vida-pessoal-tecnico-completo.docx.txt": "personal",
    "61-tools-agents-tecnico.docx.txt": "tools_agents" # we will put them in a tools module if it exists, or misc
}

TEMPLATE = """from agno.agent import Agent
from agno.models.groq import Groq
from agno.models.google import Gemini
from config.settings import settings
from typing import Optional, List, Any

def {function_name}(tools: Optional[List[Any]] = None) -> Agent:
    \"\"\"{agent_name} - Generated Stub\"\"\"
    return Agent(
        name="{agent_name}",
        model=Groq(id="llama-3.3-70b-versatile", api_key=settings.GROQ_API_KEY),
        fallback_model=Gemini(id="gemini-2.0-flash", api_key=settings.GEMINI_API_KEY),
        tools=tools or [],
        description="Agente do modulo {module_name} auto-gerado via arquitetura.",
        instructions=[
            "Você é o {agent_name}.",
            "Responda utilizando o Vault como fonte primordial de verdade quando aplicável."
        ],
        markdown=True,
    )
"""

total_generated = 0

for file_name, module_name in MODULE_MAP.items():
    file_path = TXT_DIR / file_name
    if not file_path.exists():
        continue
    
    content = file_path.read_text(encoding="utf-8")
    
    # Try to find all python function definitions matching "def create_*_agent("
    functions = re.findall(r"def (create_([a-z0-9_]+)_agent)\(", content)
    
    # Some docs might only list the registry like `"trend_scout": create_trend_scout_agent,`
    registry_funcs = re.findall(r":\s*(create_([a-z0-9_]+)_agent)", content)
    
    all_funcs = set(functions + registry_funcs)
    
    module_dir = AGENTS_DIR / module_name
    module_dir.mkdir(parents=True, exist_ok=True)
    
    for func_name, short_name in all_funcs:
        file_name_py = f"{short_name}_agent.py"
        file_path_py = module_dir / file_name_py
        
        if not file_path_py.exists():
            agent_title = short_name.replace("_", " ").title() + " Agent"
            code = TEMPLATE.format(
                function_name=func_name,
                agent_name=agent_title,
                module_name=module_name
            )
            file_path_py.write_text(code, encoding="utf-8")
            total_generated += 1

print(f"Total de agentes gerados: {total_generated}")
