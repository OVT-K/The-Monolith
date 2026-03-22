# Ref: fase4-conhecimento-integracoes-factories.docx - Prompt 4 (Skills Factory)
import re
from pathlib import Path

from config.settings import settings

class SkillsService:
    def __init__(self):
        self.skills_dir = settings.VAULT_PATH / "_config" / "skills"
        self.skills_dir.mkdir(parents=True, exist_ok=True)
        # Assuming tools are placed in meus-agentes/tools
        self.tools_dir = Path(__file__).resolve().parent.parent.parent / "tools"
        self.tools_dir.mkdir(exist_ok=True)
        self.agents_dir = Path(__file__).resolve().parent.parent.parent / "agents"

    def list_skills(self):
        """Returns meta-prompt skills (.md) and python tools (.py)"""
        skills = []
        for file in self.skills_dir.glob("*.md"):
            skills.append({"name": file.stem, "type": "skill", "path": str(file)})
        
        tools = []
        for file in self.tools_dir.glob("*_tool.py"):
             tools.append({"name": file.stem, "type": "tool", "path": str(file)})
             
        return {"skills": skills, "tools": tools}

    def create_skill(self, name: str, skill_type: str, content: str):
        if skill_type == "skill":
            filepath = self.skills_dir / f"{name}.md"
            filepath.write_text(content, encoding="utf-8")
        elif skill_type == "tool":
            filepath = self.tools_dir / f"{name}_tool.py"
            filepath.write_text(content, encoding="utf-8")
        else:
            return False
        return str(filepath)

    def associate_skill(self, agent_id: str, skill_name: str, skill_type: str):
        """
        Injects a skill's content directly into the agent's file.
        In a production env, this might be dynamic metadata instead of file mutation.
        """
        target_agent = self.agents_dir / f"{agent_id}.py"
        if not target_agent.exists():
            return False, "Agent not found"
            
        content = target_agent.read_text(encoding="utf-8")
        
        if skill_type == "skill":
            # Just read the skill md and append it to instructions if not present
            skill_cmd = f"Use proper rule: {skill_name}. "
            if skill_cmd in content:
                return True, "Skill already associated"
                
            # Naive injection for demonstration
            content = content.replace('instructions="', f'instructions="{skill_cmd}')
            
        elif skill_type == "tool":
            # Add the import and add to tools=[]
            import_statement = f"from tools.{skill_name}_tool import {skill_name}\n"
            if import_statement not in content:
                 content = import_statement + content
                 
            # Find tools list and inject via basic regex (assume tools=[x])
            if "tools=[" in content:
                 content = re.sub(r'tools=\[(.*?)\]', r'tools=[\1, ' + skill_name + ']', content)
            
        target_agent.write_text(content, encoding="utf-8")
        return True, "Associated successfully"

    def get_library(self):
        """Provides a list of official Agno tools/skills we can 'install'"""
        return [
            {"name": "WebSearch", "type": "tool", "package": "agno.tools.duckduckgo"},
            {"name": "PythonInterpreter", "type": "tool", "package": "agno.tools.python"},
            {"name": "FileSys", "type": "tool", "package": "agno.tools.file"},
        ]

skills_service = SkillsService()
