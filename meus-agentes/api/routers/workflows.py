from fastapi import APIRouter, Request, Form, BackgroundTasks
from fastapi.responses import HTMLResponse
from api.services.db import get_workspace_db
from api.services.workflow_executor import WorkflowExecutor

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.get("", response_class=HTMLResponse)
async def workflows_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/workflows.html",
        context={"active_page": "workflows", "page_title": "Workflows"},
    )


@router.get("/list", response_class=HTMLResponse)
async def workflows_list(request: Request):
    db = await get_workspace_db()
    try:
        cursor = await db.execute("SELECT * FROM workflows ORDER BY created_at DESC")
        rows = await cursor.fetchall()
        workflows = [dict(r) for r in rows]
    finally:
        await db.close()

    html_parts = []
    for w in workflows:
        steps = json.loads(w.get("steps", "[]"))
        chips = "".join(
            f'<span class="px-2 py-0.5 rounded-full bg-primary/10 text-primary text-[10px] font-bold border border-primary/20">{s}</span>'
            for s in steps
        )
        status_cls = (
            "bg-tertiary-fixed/10 text-tertiary-fixed border-tertiary-fixed/20"
            if w["status"] == "running"
            else "bg-secondary-container text-secondary border-outline-variant/20"
        )
        html_parts.append(f"""
        <div class="bg-surface-container-low p-6 rounded-xl border border-outline-variant/5 hover-lift anim-fade-in-up">
            <div class="flex items-center justify-between mb-4">
                <div class="flex items-center gap-3">
                    <span class="material-symbols-outlined text-primary">account_tree</span>
                    <span class="font-bold text-sm font-headline">{w['name']}</span>
                </div>
                <span class="text-[10px] px-2 py-0.5 rounded-full border font-bold uppercase tracking-wider {status_cls}">{w['status']}</span>
            </div>
            <div class="flex gap-2 flex-wrap mb-4">{chips if chips else '<span class="text-xs text-on-surface-variant">Sem steps configurados</span>'}</div>
            <div class="flex items-center justify-between">
                <span class="text-[10px] text-on-surface-variant uppercase tracking-widest">Última execução: {w.get('last_run') or 'Nunca'}</span>
                <button hx-post="/workflows/{w['id']}/run" hx-target="#wf-status-{w['id']}" hx-swap="outerHTML"
                        class="px-4 py-2 bg-tertiary-fixed text-on-tertiary-fixed text-xs font-bold rounded-lg press-scale hover:opacity-90 transition-all bloom-lime-box">
                    <span class="material-symbols-outlined text-sm">play_arrow</span> Executar
                </button>
            </div>
            <div id="wf-status-{w['id']}"></div>
        </div>
        """)

    if not html_parts:
        html_parts.append("""
        <div class="col-span-2 flex flex-col items-center justify-center py-24 text-on-surface-variant">
            <span class="material-symbols-outlined text-5xl mb-4">account_tree</span>
            <p class="font-headline font-bold text-lg mb-1">Nenhum workflow criado</p>
            <p class="text-sm">Crie seu primeiro workflow para começar a orquestrar agentes.</p>
        </div>
        """)

    return HTMLResponse("".join(html_parts))


@router.post("/{workflow_id}/run", response_class=HTMLResponse)
async def run_workflow(request: Request, workflow_id: int, background_tasks: BackgroundTasks):
    executor = WorkflowExecutor(workflow_id)
    background_tasks.add_task(executor.run)
    
    return HTMLResponse(
        f'<div id="wf-status-{workflow_id}" class="mt-3 text-[11px] text-tertiary-fixed font-bold uppercase tracking-widest anim-fade-in-up dot-pulse">Iniciando execução em segundo plano...</div>'
    )


@router.post("/create", response_class=HTMLResponse)
async def create_workflow(request: Request, name: str = Form(...), steps: str = Form("[]")):
    db = await get_workspace_db()
    try:
        await db.execute(
            "INSERT INTO workflows (name, steps, status) VALUES (?, ?, 'idle')",
            (name, steps),
        )
        await db.commit()
    finally:
        await db.close()
    return HTMLResponse(
        '<div class="toast-enter px-4 py-3 rounded-lg border border-tertiary-fixed bg-surface-container-high text-tertiary-fixed text-sm">Workflow criado com sucesso.</div>',
        headers={"HX-Trigger": "workflowCreated"},
    )
