# Ref: fase5-modulos-negocio-configuracoes.docx - Prompt 3 (Meeting Router)
import json
import asyncio
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Request, Body
from fastapi.responses import HTMLResponse, JSONResponse
from sse_starlette.sse import EventSourceResponse
from pydantic import BaseModel

from config.settings import settings

router = APIRouter(prefix="/meeting", tags=["meeting"])

# Global mock store for meeting states (in a real app, use Redis)
active_meetings = {}

class MeetingStart(BaseModel):
    topic: str
    agents: list[str]

@router.get("", response_class=HTMLResponse)
async def meeting_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/meeting.html",
        context={"active_page": "meeting", "page_title": "AI Meeting Hub"},
    )

@router.post("/start", response_class=JSONResponse)
async def start_meeting(payload: MeetingStart = Body(...)):
    meeting_id = f"mtg_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    active_meetings[meeting_id] = {
        "topic": payload.topic,
        "agents": payload.agents, # ["qa", "roadmap", "writer"]
        "history": [],
        "current_turn": 0,
        "active": True
    }
    return {"status": "started", "meeting_id": meeting_id}

@router.post("/{meeting_id}/next")
async def next_turn(meeting_id: str):
    """
    SSE stream endpoint advancing the meeting by asking the next agent in round-robin fashion.
    """
    if meeting_id not in active_meetings:
         return JSONResponse(status_code=404, content={"error": "Meeting not found"})
         
    meeting = active_meetings[meeting_id]
    
    if not meeting["agents"]:
         return JSONResponse(status_code=400, content={"error": "No agents in meeting"})
         
    agent_name = meeting["agents"][meeting["current_turn"] % len(meeting["agents"])]
    meeting["current_turn"] += 1

    async def event_generator():
        try:
             from agent_factory import get_agent
             agent = get_agent(agent_name)
             if not agent:
                  yield {"event": "error", "data": json.dumps({"error": f"Agent {agent_name} not found"})}
                  return
                  
             # Build shared context
             context_prompt = f"Topic: {meeting['topic']}\n"
             if meeting["history"]:
                  context_prompt += "Previous messages:\n"
                  for msg in meeting["history"]:
                       context_prompt += f"[{msg['agent']}]: {msg['content']}\n"
             context_prompt += f"\nYour turn {agent_name}. Speak your mind considering the above context."

             def _run():
                 return agent.run(context_prompt, stream=False)
             
             resp = await asyncio.to_thread(_run)
             response_text = resp.content if hasattr(resp, "content") else str(resp)

             # Add to history
             meeting["history"].append({"agent": agent_name, "content": response_text})

             # Chunk stream to UI
             yield {"event": "message", "data": json.dumps({"type": "chunk", "agent": agent_name, "content": response_text})}
             
        except Exception as e:
             yield {"event": "error", "data": json.dumps({"error": str(e)})}
             
        yield {"event": "done", "data": "[DONE]"}

    return EventSourceResponse(event_generator())


@router.post("/{meeting_id}/ask")
async def ask_specific(meeting_id: str, payload: dict = Body(...)):
    """Target a specific agent inside the meeting room out of standard turn order"""
    if meeting_id not in active_meetings:
         return JSONResponse(status_code=404, content={"error": "Meeting not found"})
         
    meeting = active_meetings[meeting_id]
    target_agent = payload.get("agent_name")
    question = payload.get("question")
    
    # Very similar logic to /next but forced context
    # Usually this would also be SSE, keeping it JSON for difference in implementation
    try:
         from agent_factory import get_agent
         agent = get_agent(target_agent)
         context_prompt = f"We are discussing: {meeting['topic']}\n"
         if meeting["history"]:
              context_prompt += "Previous chat context omitted for brevity.\n"
         context_prompt += f"User explicitly asked you: {question}"

         resp = await asyncio.to_thread(lambda: agent.run(context_prompt))
         answer = resp.content if hasattr(resp, "content") else str(resp)
         
         meeting["history"].append({"agent": target_agent, "content": answer})
         return {"agent": target_agent, "answer": answer}
         
    except Exception as e:
         return JSONResponse(status_code=500, content={"error": str(e)})


@router.get("/{meeting_id}/summary", response_class=JSONResponse)
async def summarize_meeting(meeting_id: str):
    if meeting_id not in active_meetings:
         return JSONResponse(status_code=404, content={"error": "Meeting not found"})

    meeting = active_meetings[meeting_id]
    from agent_factory import get_agent
    try:
         # Use a special doc agent or fallback
         agent = get_agent("writer") or get_agent("qa")
         block = "\n".join([f"{m['agent']}: {m['content']}" for m in meeting["history"]])
         prompt = f"Summarize this meeting into a clear markdown document: Topic: {meeting['topic']}\n\n{block}"
         
         resp = await asyncio.to_thread(lambda: agent.run(prompt))
         summary = resp.content if hasattr(resp, "content") else str(resp)
         
         # Save to Vault
         vault_dir = settings.VAULT_PATH / "meetings"
         vault_dir.mkdir(parents=True, exist_ok=True)
         file_path = vault_dir / f"{meeting_id}.md"
         file_path.write_text(f"# Meeting Summary: {meeting['topic']}\n\n{summary}", encoding="utf-8")
         
         meeting["active"] = False # End meeting
         
         return {"status": "success", "file": str(file_path), "summary": summary}
         
    except Exception as e:
         return JSONResponse(status_code=500, content={"error": str(e)})
