# Ref: fase2-core-plataforma.docx - Prompt 3 (Rotas kanban)
import json
import asyncio
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse
from sse_starlette.sse import EventSourceResponse

from api.services.task_service import task_service, TaskCreate, TaskUpdateAgent
from api.services.db import get_workspace_db
from api.queue.queue import task_queue
from api.queue.models import TaskPayload

router = APIRouter(prefix="/tasks", tags=["kanban"])


@router.get("", response_class=JSONResponse)
async def list_tasks(request: Request, agent: str = None):
    """GET /tasks — Retorna a lista de tarefas, permitindo filtrar por agent."""
    user_id = request.state.user_id
    tasks = await task_service.get_all_tasks(user_id, agent)
    return {"tasks": tasks}


@router.post("", response_class=JSONResponse)
async def create_kanban_task(request: Request, task: TaskCreate):
    """POST /tasks — Cria uma nova tarefa na board e envia pro queue async."""
    user_id = request.state.user_id
    res = await task_service.create_task(user_id, task)
    return res


@router.put("/{task_id}/retry", response_class=JSONResponse)
async def retry_task(request: Request, task_id: str):
    """PUT /tasks/{id}/retry — Recoloca na fila com retry_count = 0."""
    user_id = request.state.user_id
    db = await get_workspace_db()
    try:
        cursor = await db.execute(
            "SELECT agent, title, description FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )
        row = await cursor.fetchone()
        if not row:
            return JSONResponse(status_code=404, content={"error": "Not found"})
            
        agent, title, description = row
        # Update as pending
        await db.execute(
            "UPDATE tasks SET status = 'pending', updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (task_id,)
        )
        await db.commit()

        # Re-envelope and push to queue
        payload = TaskPayload(
            id=task_id,
            user_id=user_id,
            agent=agent,
            message=title + "\n" + description,
            retry_count=0
        )
        await task_queue.enqueue(payload)
    finally:
        await db.close()
        
    # Emit SSE update
    await task_service.broadcast(user_id, "task.updated", {"id": task_id, "status": "pending"})
    return {"status": "retrying"}


@router.put("/{task_id}/agent", response_class=JSONResponse)
async def reassign_task_agent(request: Request, task_id: str, payload: TaskUpdateAgent):
    """PUT /tasks/{id}/agent — Reatribui uma tarefa a outro agente (apenas visual, ou re-dispatch)."""
    user_id = request.state.user_id
    await task_service.update_agent(user_id, task_id, payload.agent)
    return {"status": "ok"}


@router.get("/events")
async def sse_kanban_events(request: Request):
    """GET /tasks/events (SSE) — Stream de eventos (created, updated, completed)."""
    user_id = request.state.user_id
    queue = task_service.subscribe(user_id)

    async def event_generator():
        try:
            while True:
                if await request.is_disconnected():
                    break
                try:
                    event_data = await asyncio.wait_for(queue.get(), timeout=1.0)
                    yield {
                        "event": event_data["event"],
                        "data": json.dumps(event_data["data"])
                    }
                except asyncio.TimeoutError:
                    yield {"event": "ping", "data": ""}
        finally:
            task_service.unsubscribe(user_id, queue)

    return EventSourceResponse(event_generator())


# Rota HTML legado preservada, servida a partir do prefixo /kanban 
# (Registrada em agent_os.py -> app.include_router(kanban_router))
router_html = APIRouter(prefix="/kanban", tags=["kanban-ui"])

@router_html.get("", response_class=HTMLResponse)
async def kanban_page(request: Request):
    """Retorna o template HTML principal da board Kanban."""
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/kanban.html",
        context={"active_page": "kanban", "page_title": "Kanban"},
    )

