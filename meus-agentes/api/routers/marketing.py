import os
import json
import asyncio
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse
from sse_starlette.sse import EventSourceResponse

from config.settings import settings

router = APIRouter(prefix="/marketing", tags=["marketing"])

# Agent registry for dynamic loading
_marketing_agents = {
    "instagram": "agents.marketing.instagram_agent.instagram_agent",
    "tiktok": "agents.marketing.tiktok_agent.tiktok_agent",
    "x": "agents.marketing.x_agent.x_agent"
}

def _get_agent(platform: str):
    module_path = _marketing_agents.get(platform)
    if not module_path:
        return None
    import importlib
    mod_name, obj_name = module_path.rsplit(".", 1)
    # mod_name -> agents.marketing.instagram_agent
    mod = importlib.import_module(mod_name)
    return getattr(mod, obj_name)


@router.get("", response_class=HTMLResponse)
async def marketing_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/marketing.html",
        context={"active_page": "marketing", "page_title": "Marketing Autônomo"},
    )


@router.post("/{platform}/generate")
async def generate_post(platform: str, request: Request):
    """
    SSE stream endpoint for generating content for the requested platform.
    Auto saves at the end using Vault mechanisms.
    """
    body = await request.json()
    topic = body.get("topic", "")
    
    agent = _get_agent(platform)
    if not agent:
         return JSONResponse(status_code=404, content={"error": "Platform not mapped to Agent"})

    async def event_generator():
        # Offload run inside asyncio to avoid blocking
        try:
             def _run():
                 return agent.run(topic, stream=False)
             
             resp = await asyncio.to_thread(_run)
             msg = resp.content
             
             # Simulated Chunking over HTTP 
             yield {"event": "message", "data": json.dumps({"type": "chunk", "content": f"{msg}"})}

             # Save to Vault History automatically
             history_dir = settings.VAULT_PATH / "marketing" / platform
             history_dir.mkdir(parents=True, exist_ok=True)
             date_str = datetime.now().strftime("%Y-%m-%d_%H%M%S")
             
             # Extract simple hook as slug
             hook = topic[:15].strip().replace(" ", "-").lower() or "post"
             filename = history_dir / f"{date_str}-{hook}.md"
             filename.write_text(msg, encoding="utf-8")
             
        except Exception as e:
             yield {"event": "error", "data": json.dumps({"error": str(e)})}
             
        yield {"event": "done", "data": "[DONE]"}

    return EventSourceResponse(event_generator())


@router.get("/{platform}/history", response_class=JSONResponse)
async def marketing_history(platform: str):
    """Reads latest files from vault/marketing/{platform}"""
    history_dir = settings.VAULT_PATH / "marketing" / platform
    history = []
    
    if history_dir.exists():
         for file in sorted(history_dir.glob("*.md"), key=os.path.getmtime, reverse=True)[:10]:
             # Just read top lines as an excerpt
             content = file.read_text(encoding="utf-8")
             excerpt = content[:50] + "..." if len(content) > 50 else content
             history.append({
                  "filename": file.name,
                  "excerpt": excerpt,
                  "date": datetime.fromtimestamp(os.path.getmtime(file)).isoformat()
             })
             
    return {"history": history}
