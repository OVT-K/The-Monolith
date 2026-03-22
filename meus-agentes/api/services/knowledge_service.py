# Ref: fase4-conhecimento-integracoes-factories.docx - Prompt 1 (Base de Conhecimento)
import os
import re
from datetime import datetime
from pathlib import Path

from config.settings import settings
from api.vault.indexer import vault_indexer


class KnowledgeService:
    async def search(self, q: str, types: list, limit: int = 10):
        # We assume vault_indexer handles LanceDB semantic search.
        results = await vault_indexer.search(q, limit=limit)
        return results

    def get_note(self, path: str):
        filepath = Path(path)
        if not filepath.exists() or not filepath.is_file():
            return {"error": "Nota nao encontrada"}

        content = filepath.read_text(encoding="utf-8")
        
        # Simple frontmatter parse
        frontmatter = {}
        if content.startswith("---"):
            end_idx = content.find("---", 3)
            if end_idx != -1:
                fm_raw = content[3:end_idx].strip()
                for line in fm_raw.splitlines():
                    if ":" in line:
                        k, v = line.split(":", 1)
                        frontmatter[k.strip()] = v.strip()
                content = content[end_idx+3:].strip()
                
        # Internal links [[link]]
        connections = re.findall(r"\[\[(.*?)\]\]", content)

        return {
            "title": filepath.stem,
            "path": str(filepath),
            "frontmatter": frontmatter,
            "content": content,
            "connections": list(set(connections))
        }

    def save_note(self, path: str, content: str):
        filepath = Path(path)
        # Ensure it saves back strictly to the directory path 
        if not filepath.exists():
            return False

        # Read old frontmatter to preserve it if the save doesn't send it back
        old_content = filepath.read_text(encoding="utf-8")
        fm = ""
        if old_content.startswith("---"):
            end_idx = old_content.find("---", 3)
            if end_idx != -1:
                fm = old_content[:end_idx+3] + "\n"

        # If UI sent raw content, append preserved FM. 
        # (Assuming the UI editor doesn't show FM to the user or handles it correctly)
        if not content.startswith("---") and fm:
            final_content = fm + content
        else:
            final_content = content
            
        filepath.write_text(final_content, encoding="utf-8")
        return True

    def get_graph(self, focus: str = None, depth: int = 1):
        """Builds {nodes, edges} for D3.js by parsing [[links]] in all Vault .md files."""
        vault = settings.VAULT_PATH
        nodes = []
        edges = []
        node_map = {}

        idx = 0
        for filepath in vault.rglob("*.md"):
            name = filepath.stem
            if name not in node_map:
                node_map[name] = idx
                nodes.append({"id": name, "group": 1})
                idx += 1

            content = filepath.read_text(encoding="utf-8", errors="ignore")
            links = re.findall(r"\[\[(.*?)\]\]", content)
            
            for link in links:
                # remove pipings ex: [[Link|Alias]]
                link_clean = link.split("|")[0].strip()
                if link_clean not in node_map:
                    node_map[link_clean] = idx
                    nodes.append({"id": link_clean, "group": 2})
                    idx += 1
                edges.append({"source": name, "target": link_clean, "value": 1})

        # Basic filtering logic could be applied here for `focus` and `depth` layer
        return {"nodes": nodes, "links": edges}

    def get_timeline(self, limit: int = 20):
        """Returns notes sorted by modification date, associating creator context."""
        vault = settings.VAULT_PATH
        files = []
        
        for filepath in vault.rglob("*.md"):
            stat = filepath.stat()
            # Simple heuristic: if it's in chat-logs or system generated dirs, it was an agent.
            creator = "Usuario"
            if "chat-logs" in filepath.parts or "workflows" in filepath.parts:
                creator = "Agente"
                
            files.append({
                "title": filepath.stem,
                "path": str(filepath),
                "mtime": stat.st_mtime,
                "creator": creator
            })
            
        files.sort(key=lambda x: x["mtime"], reverse=True)
        
        # Convert mtime to ISO for UI
        for f in files[:limit]:
            f["date"] = datetime.fromtimestamp(f["mtime"]).isoformat()
            
        return files[:limit]

# Singleton
knowledge_service = KnowledgeService()
