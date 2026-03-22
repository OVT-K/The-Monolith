"""Setup script — initializes workspace DB, vault structure, and seeds base agents."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from api.services.db import init_workspace_db
from config.settings import settings


VAULT_CONFIG_FILES = {
    "STACK.md": "# Stack Permitida\n\nPython 3.12+, Agno, FastAPI, HTMX, Groq, Gemini, LanceDB, SQLite.\n",
    "CODE_STANDARDS.md": "# Code Standards\n\n- snake_case para arquivos e funções\n- PascalCase para classes\n- Type hints em tudo\n- Nunca lógica de negócio em instructions de agentes\n",
    "AGENT_BEHAVIOR.md": "# Agent Behavior\n\n- Tom: direto, técnico, sem rodeios\n- Autonomia: executar sem perguntar quando contexto claro\n- Quando ambíguo: perguntar antes de agir\n",
    "VAULT_STRUCTURE.md": "# Vault Structure\n\n```\nvault/\n├── _config/         <- regras da plataforma\n├── pesquisas/       <- Research Agent\n├── projetos/        <- Doc Agent\n├── aprendizados/    <- Learning Agent\n└── inbox/           <- Task Agent\n```\n",
    "WORKFLOW.md": "# Dev Workflow\n\n1. Antes de codar: QA Agent — contexto do projeto\n2. Durante: Task Agent — capturar bugs\n3. Ao terminar: Doc Agent — documentar sessão\n4. Semanalmente: Roadmap Agent — repriorizar\n",
}

VAULT_SKILLS = {
    "skills/agno.md": "# Agno Framework\n\nUse `agno.agent.Agent` with factory pattern `create_{name}_agent() -> Agent`.\nAlways define Groq primary + Gemini fallback.\n",
    "skills/python.md": "# Python Standards\n\nType hints everywhere. Pydantic v2 for models. Async first.\n",
    "skills/fastapi.md": "# FastAPI Standards\n\nOne router per module. Mount under `/api/routers/`. Use lifespan for setup.\n",
    "skills/obsidian.md": "# Obsidian Integration\n\nFiles in kebab-case. Frontmatter required. Tags are flat lists.\n",
}


async def main() -> None:
    print("Initializing workspace database...")
    await init_workspace_db()
    print("  [OK] workspace.db tables created")

    vault = settings.VAULT_PATH
    print(f"\nSetting up vault at: {vault}")
    config_dir = vault / "_config"
    for subdir in ["_config", "pesquisas", "projetos", "aprendizados", "inbox", "_config/skills"]:
        (vault / subdir).mkdir(parents=True, exist_ok=True)
    print("  [OK] Vault directory structure created")

    for filename, content in VAULT_CONFIG_FILES.items():
        target = config_dir / filename
        if not target.exists():
            target.write_text(content, encoding="utf-8")
            print(f"  [OK] Created {target}")

    for filepath, content in VAULT_SKILLS.items():
        target = vault / "_config" / filepath
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            target.write_text(content, encoding="utf-8")
            print(f"  [OK] Created {target}")

    print("\nSetup complete! Run: uv run python agent_os.py"  )



if __name__ == "__main__":
    asyncio.run(main())
