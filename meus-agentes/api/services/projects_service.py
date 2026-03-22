# Ref: fase3-workflows-projetos.docx - Prompt 2 (Projetos e Roadmap)
"""Projects service — reads directly from the Vault and interacts with Roadmap Agent."""

import os
import re
from pathlib import Path
from datetime import datetime

from config.settings import settings
from agent_factory import get_agent


class ProjectsService:
    def list_projects(self) -> list[dict]:
        """Reads vault/projetos/*/README.md and returns simplified metadata."""
        projetos_dir = settings.VAULT_PATH / "projetos"
        if not projetos_dir.exists():
            return []

        projects = []
        for p_dir in projetos_dir.iterdir():
            if p_dir.is_dir():
                readme_path = p_dir / "README.md"
                if readme_path.exists():
                    # Parse basic title from markdown
                    content = readme_path.read_text(encoding="utf-8")
                    title = p_dir.name
                    desc = "Projeto"
                    
                    # Try to extract first # Header
                    m = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
                    if m:
                        title = m.group(1).strip()
                        
                    projects.append({
                        "id": p_dir.name,
                        "title": title,
                        "description": desc,
                        "path": str(readme_path)
                    })
        return projects

    def get_roadmap(self, project_id: str) -> list[dict]:
        """Reads roadmap items from ideas/, bugs/, inbox/ inside the project folder."""
        # Simplified: read a simulated roadmap.md or ideas folder
        p_dir = settings.VAULT_PATH / "projetos" / project_id
        if not p_dir.exists():
            return []
            
        # In a real app we'd parse frontmatter. For now, we return mock items
        return [
            {"id": "feat-1", "title": "Implementar SSE no Dashboard", "type": "idea", "rice_score": 0},
            {"id": "bug-2", "title": "Corrigir delay no Drag and Drop", "type": "bug", "rice_score": 0},
        ]

    def prioritize_roadmap(self, project_id: str) -> str:
        """Invokes the Agent to recalculate RICE scores for given roadmap items."""
        # Use a QA or Roadmap agent to act upon the contents
        try:
            agent = get_agent("roadmap")  # Will fallback to simple agent if not exists
        except Exception:
            agent = get_agent("qa")
            
        items = self.get_roadmap(project_id)
        prompt = f"Calcule o RICE Score para as seguintes tarefas do projeto {project_id}:\n{items}\nEstime valores realistas de Reach, Impact, Confidence e Effort (1-10)."
        
        response = agent.run(prompt)
        content = response.content if hasattr(response, "content") else str(response)
        
        # Save output to a roadmap prioritize log
        date_str = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        vault_dir = settings.VAULT_PATH / "projetos" / project_id / "logs"
        vault_dir.mkdir(parents=True, exist_ok=True)
        log_path = vault_dir / f"prioritization-{date_str}.md"
        
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(f"# Prioritization Run\n\n{content}")
            
        return content

    def create_adr(self, slug: str, title: str, status: str, context: str, decision: str) -> str:
        """Creates an Architecture Decision Record in vault/decisoes/"""
        vault_dir = settings.VAULT_PATH / "decisoes"
        vault_dir.mkdir(parents=True, exist_ok=True)
        
        if not slug.endswith(".md"):
            slug += ".md"
            
        filepath = vault_dir / slug
        date_str = datetime.now().strftime("%Y-%m-%d")
        
        md_content = f"""---
title: "{title}"
date: {date_str}
status: {status}
---

# {title}

## Contexto
{context}

## Decisão
{decision}
"""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(md_content)
            
        return str(filepath)


# Singleton
projects_service = ProjectsService()
