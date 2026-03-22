# Ref: fase4-conhecimento-integracoes-factories.docx - Prompt 3 (Agent Factory Rotas)
import json
import asyncio
from pathlib import Path
from fastapi import APIRouter, Request, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse
from sse_starlette.sse import EventSourceResponse

from config.settings import settings


router = APIRouter(prefix="/factory/agents", tags=["agent-factory"])

@router.get("", response_class=HTMLResponse)
async def builder_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/agent_factory.html",
        context={"active_page": "agent_factory", "page_title": "Agent Factory"},
    )

@router.post("/build")
async def build_agent_stream(request: Request):
    """
    SSE Endpoint for Agent Builder Chat.
    Interacts with the `agent_builder_agent` and streams updates, 
    potentially emitting extra custom json hooks for UI Code Editor parsing.
    """
    body = await request.json()
    message = body.get("message", "Gere um agente")
    
    # We dynamically load the agent to prevent circular imports if not needed at boot
    from agents.agent_builder_agent import agent_builder_agent
    
    async def event_generator():
        # Fallback mechanism if groq unavailable
        # Normally we'd patch the agent model here if needed

        yield {
            "event": "message",
            "data": json.dumps({"type": "chunk", "content": "Analizando solitação e construindo agente...\n"})
        }

        try:
            # We run the agent synchronously in a thread because Agno might block
            def _run():
                return agent_builder_agent.run(message, stream=False)
            
            response = await asyncio.to_thread(_run)
            
            # Simulated chunking for UI effect + hook emission
            # If the response contains python code block, UI parses it or we emit a special event.
            if "```python" in response.content:
                yield {
                    "event": "message",
                    "data": json.dumps({"type": "code_update", "code": response.content})
                }
                
            yield {
                "event": "message",
                "data": json.dumps({"type": "chunk", "content": response.content})
            }
                
        except Exception as e:
            yield {
                "event": "error",
                "data": json.dumps({"error": str(e)})
            }
            
        yield {"event": "done", "data": "[DONE]"}

    return EventSourceResponse(event_generator())


@router.post("/{agent_id}/publish")
async def publish_agent(agent_id: str):
    """
    Publishes an agent by dynamic loading.
    In a real massive system, we would inject it into a Registry Dict without restarting.
    Here we simulate the register entry.
    """
    agents_dir = Path(__file__).resolve().parent.parent.parent / "agents"
    target_py = agents_dir / f"{agent_id}.py"
    if not target_py.exists():
         return JSONResponse(status_code=404, content={"error": "Agent file not found."})
         
    # Simulated registry increment (a real hot-reload might use importlib.reload)
    return {"status": "published", "agent_id": agent_id, "version": "1.0.1"}


@router.get("/{agent_id}/test")
async def test_agent(agent_id: str, message: str = "Hello"):
    """
    SSE Endpoint to playground an agent right after building it.
    """
    async def event_generator():
        yield {"event": "message", "data": json.dumps({"type": "chunk", "content": f"[Simulated Output for {agent_id}] Recebi: {message}"})}
        yield {"event": "done", "data": "[DONE]"}

    return EventSourceResponse(event_generator())
