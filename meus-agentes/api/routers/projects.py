# Ref: fase3-workflows-projetos.docx - Prompt 2 (Rotas de projetos)
from pathlib import Path
from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from api.services.db import get_workspace_db
from api.services.agent_root_scanner import AgentRootScanner
from api.services.projects_service import projects_service

router = APIRouter(prefix="/projects", tags=["projects"])


class ADRCreate(BaseModel):
    slug: str
    title: str
    status: str
    context: str
    decision: str


@router.get("", response_class=HTMLResponse)
async def projects_page(request: Request):
    """Main page serving both agent roots configuration and vault projects."""
    db = await get_workspace_db()
    try:
        cursor = await db.execute("SELECT * FROM agent_roots ORDER BY created_at DESC")
        roots = [dict(r) for r in await cursor.fetchall()]
    finally:
        await db.close()

    vault_projects = projects_service.list_projects()

    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/projects.html",
        context={
            "active_page": "projects", 
            "page_title": "Projetos", 
            "roots": roots,
            "vault_projects": vault_projects
        },
    )


# ── Vault Projects & Roadmap ──────────────────────────────────────────────────

@router.get("/list", response_class=JSONResponse)
async def list_projects(request: Request):
    """GET /projects/list — API JSON"""
    projects = projects_service.list_projects()
    return {"projects": projects}


@router.post("/{project_id}/roadmap/prioritize")
async def prioritize_roadmap(request: Request, project_id: str):
    """POST /projects/{id}/roadmap/prioritize — Executa o Agent RICE"""
    result = projects_service.prioritize_roadmap(project_id)
    return HTMLResponse(f"""
        <div class="toast-enter px-4 py-3 rounded-lg border border-primary bg-primary-container text-on-primary-container text-sm">
            Roadmap priorizado com Inteligência RICE.
        </div>
        <div class="prose prose-invert prose-sm markdown-content mt-4">
            {result}
        </div>
    """)


@router.post("/{project_id}/adrs", response_class=JSONResponse)
async def create_adr(request: Request, project_id: str, adr: ADRCreate):
    """POST /projects/{id}/adrs — Cria arquivo Markdown ADR."""
    path = projects_service.create_adr(
        slug=adr.slug,
        title=adr.title,
        status=adr.status,
        context=adr.context,
        decision=adr.decision
    )
    return {"status": "created", "path": path}


# ── Legacy / Settings: Agent Roots ─────────────────────────────────────────────

@router.post("/roots/add", response_class=HTMLResponse)
async def add_root(request: Request, path: str = Form(...), label: str = Form("")):
    resolved = Path(path).expanduser().resolve()
    if not resolved.exists():
        return HTMLResponse(
            f'<div class="toast-enter px-4 py-3 rounded-lg border border-error bg-surface-container-high text-error text-sm">Caminho não encontrado: {path}</div>'
        )
    db = await get_workspace_db()
    try:
        await db.execute(
            "INSERT OR IGNORE INTO agent_roots (path, label) VALUES (?, ?)",
            (str(resolved), label or resolved.name),
        )
        await db.commit()
    finally:
        await db.close()
    return HTMLResponse(
        f'<div class="toast-enter px-4 py-3 rounded-lg border border-tertiary-fixed bg-surface-container-high text-tertiary-fixed text-sm">Pasta <strong>{resolved.name}</strong> registrada.</div>',
        headers={"HX-Trigger": "rootAdded"},
    )


@router.post("/roots/{root_id}/scan", response_class=HTMLResponse)
async def scan_root(request: Request, root_id: int):
    db = await get_workspace_db()
    try:
        cursor = await db.execute("SELECT * FROM agent_roots WHERE id=?", (root_id,))
        row = await cursor.fetchone()
        if not row:
            return HTMLResponse("Raiz não encontrada.", status_code=404)
        root_path = Path(row["path"])
        scanner = AgentRootScanner()
        count = scanner.scan_and_register(root_path, label=row["label"])
        await db.execute(
            "UPDATE agent_roots SET last_scan=CURRENT_TIMESTAMP, agents_found=? WHERE id=?",
            (count, root_id),
        )
        await db.commit()
    finally:
        await db.close()
    return HTMLResponse(
        f'<div class="toast-enter px-4 py-3 rounded-lg border border-primary bg-surface-container-high text-primary text-sm">{count} agentes encontrados e registrados.</div>',
        headers={"HX-Trigger": "scanComplete"},
    )


@router.delete("/roots/{root_id}", response_class=HTMLResponse)
async def delete_root(request: Request, root_id: int):
    db = await get_workspace_db()
    try:
        await db.execute("DELETE FROM agent_roots WHERE id=?", (root_id,))
        await db.commit()
    finally:
        await db.close()
    return HTMLResponse("", headers={"HX-Trigger": "rootDeleted"})


@router.get("/roots/list", response_class=HTMLResponse)
async def list_roots(request: Request):
    db = await get_workspace_db()
    try:
        cursor = await db.execute("SELECT * FROM agent_roots ORDER BY created_at DESC")
        roots = [dict(r) for r in await cursor.fetchall()]
    finally:
        await db.close()

    if not roots:
        return HTMLResponse("""
            <div class="flex flex-col items-center py-12 text-on-surface-variant">
                <span class="material-symbols-outlined text-4xl mb-3">folder_off</span>
                <p class="text-sm">Nenhuma pasta de agentes registrada.</p>
            </div>
        """)

    html_parts = []
    for r in roots:
        status_dot = "bg-tertiary-fixed anim-glow-pulse" if r["active"] else "bg-secondary"
        html_parts.append(f'''
        <div class="bg-surface-container-high p-4 rounded-lg border border-outline-variant/10 flex items-center justify-between gap-4 anim-fade-in-up hover-lift">
            <div class="flex items-center gap-3 min-w-0">
                <span class="w-2 h-2 rounded-full {status_dot} flex-shrink-0"></span>
                <div class="min-w-0">
                    <p class="font-bold text-sm text-on-surface truncate">{r['label']}</p>
                    <p class="text-[10px] text-on-surface-variant font-mono truncate">{r['path']}</p>
                </div>
            </div>
            <div class="flex items-center gap-2 flex-shrink-0">
                <span class="text-[10px] bg-primary/10 text-primary px-2 py-0.5 rounded-full border border-primary/20">{r['agents_found']} agentes</span>
                <button hx-post="/projects/roots/{r['id']}/scan" hx-target="#toast-container" hx-swap="beforeend"
                        class="p-2 text-on-surface-variant hover:text-tertiary-fixed transition-colors" title="Reindexar">
                    <span class="material-symbols-outlined text-sm">refresh</span>
                </button>
                <button hx-delete="/projects/roots/{r['id']}" hx-target="closest div" hx-swap="outerHTML"
                        class="p-2 text-on-surface-variant hover:text-error transition-colors" title="Remover">
                    <span class="material-symbols-outlined text-sm">delete</span>
                </button>
            </div>
        </div>
        ''')
    return HTMLResponse("".join(html_parts))
