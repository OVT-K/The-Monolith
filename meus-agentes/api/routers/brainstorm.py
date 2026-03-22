# Ref: fase5-modulos-negocio-configuracoes.docx - Prompt 3 (Brainstorm Router)
import json
import asyncio
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Request, Body
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from config.settings import settings

router = APIRouter(prefix="/brainstorm", tags=["brainstorm"])

class BrainstormStart(BaseModel):
    topic: str
    agents: list[str]

@router.get("", response_class=HTMLResponse)
async def brainstorm_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/brainstorm.html",
        context={"active_page": "brainstorm", "page_title": "Agile Brainstorm Board"},
    )

@router.post("/{board_id}/generate")
async def generate_ideas(board_id: str, payload: BrainstormStart = Body(...)):
    """
    Spins N agents in parallel using asyncio.gather to produce high yield ideas simultaneously
    """
    agents_names = payload.agents
    topic = payload.topic
    
    ideas = []
    
    async def fetch_idea(agent_name):
        try:
             from agent_factory import get_agent
             agent = get_agent(agent_name)
             if not agent: return None
             prompt = f"Gere uma ideia única, curta e altamente inovadora relacionada ao tema '{topic}'. Seja direto e criativo."
             resp = await asyncio.to_thread(lambda: agent.run(prompt))
             content = resp.content if hasattr(resp, "content") else str(resp)
             return {"agent": agent_name, "idea": content}
        except Exception:
             return None

    # Paralelismo real batendo nas APIs simultaneamente
    tasks = [fetch_idea(name) for name in agents_names]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    for r in results:
         if isinstance(r, dict):
             ideas.append(r)
             
    return {"board_id": board_id, "topic": topic, "ideas": ideas}


@router.post("/{board_id}/evaluate")
async def evaluate_ideas(board_id: str, payload: dict = Body(...)):
    """Passes a selected subset of ideas to a Validator agent to score them"""
    ideas_text = payload.get("ideas", [])
    if not ideas_text:
         return {"error": "No ideas sent"}
         
    try:
         from agent_factory import get_agent
         qa_agent = get_agent("qa")
         
         formatted = "\n".join([f"- {i}" for i in ideas_text])
         prompt = f"Avalie estas ideias e dê uma pontuação de 0 a 10 para cada uma, dizendo rapidamente o porquê:\n{formatted}"
         
         resp = await asyncio.to_thread(lambda: qa_agent.run(prompt))
         evaluation = resp.content if hasattr(resp, "content") else str(resp)
         
         return {"evaluation": evaluation}
    except Exception as e:
         return JSONResponse(status_code=500, content={"error": str(e)})


@router.post("/{board_id}/promote")
async def promote_ideas(board_id: str, payload: dict = Body(...)):
    """Saves winning ideas to Vault"""
    ideas = payload.get("ideas", [])
    topic = payload.get("topic", "Brainstorm")
    
    vault_dir = settings.VAULT_PATH / "ideias"
    vault_dir.mkdir(parents=True, exist_ok=True)
    
    content = f"# Ideias Aprovadas: {topic}\n\n"
    for idx, idea in enumerate(ideas):
         content += f"## Ideia {idx+1}\n{idea}\n\n"
         
    file_path = vault_dir / f"{datetime.now().strftime('%Y%m%d')}-{board_id}.md"
    file_path.write_text(content, encoding="utf-8")
    
    return {"status": "promoted", "file": str(file_path)}
