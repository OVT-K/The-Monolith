# Ref: fase1-doc-tecnico-prompts-cursor.docx - Seção 5 (Lifespan FastAPI)
# Ref: agent-workspace-platform-doc.docx - Seção 6 (Estrutura de Pastas)
"""Monolith — Agent Workspace Platform entry point."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from config.settings import settings
from api.services.db import init_workspace_db

from api.routers.dashboard import router as dashboard_router
from api.routers.chat import router as chat_router
from api.routers.kanban import router as kanban_router
from api.routers.workflows import router as workflows_router
from api.routers.agent_factory_ui import router as agent_factory_router
from api.routers.skills_factory import router as skills_factory_router
from api.routers.projects import router as projects_router
from api.routers.integrations import router as integrations_router
from api.routers.overview import router as overview_router
from api.routers.placeholder import router as placeholder_router
from api.routers.knowledge import router as knowledge_router
from api.routers.search import router as search_router
from api.routers.auth import router as auth_router
from api.routers.notifications import router as notifications_router
from api.routers.marketing import router as marketing_router
from api.routers.financial import router as financial_router
from api.routers.meeting import router as meeting_router
from api.routers.brainstorm import router as brainstorm_router
from api.routers.settings import router as settings_router

# Business modules
from api.routers.tiktok import router as tiktok_router
from api.routers.news import router as news_router
from api.routers.techresearch import router as techresearch_router
from api.routers.council import router as council_router
from api.routers.trading import router as trading_router
from api.routers.revenue import router as revenue_router
from api.routers.personal import router as personal_router

from api.auth.middleware import AuthMiddleware
from api.auth.service import ensure_default_admin
from api.queue.queue import task_queue
from api.queue.recovery import startup_recovery
from api.vault.indexer import vault_indexer
from api.vault.watcher import vault_watcher
from api.vault.sync_service import sync_service
from api.workflows.scheduler import workflow_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Initialize / migrate the workspace database
    await init_workspace_db()

    # 2. Create the default admin user if the DB is empty
    await ensure_default_admin()

    # 3. Start background task workers (3 concurrent)
    await task_queue.start_workers(n=3)

    # 4. Re-enqueue any tasks that were in 'running' state at last shutdown
    await startup_recovery()

    # 5. Load LanceDB vault index (non-blocking — uses existing index if available)
    vault_path = str(settings.VAULT_PATH)
    sync_service.setup(vault_path)
    await vault_indexer.load(recreate=False)

    # 6. Start vault file watcher (watchdog thread)
    vault_watcher.start()

    # 7. Start the APScheduler for workflows
    workflow_scheduler.start()

    # 8. Start Alert Engine (integrations)
    import asyncio
    from api.integrations.alert_engine import alert_engine
    alert_engine_task = asyncio.create_task(alert_engine.start())

    # Print API key status
    keys = {
        "GROQ": settings.GROQ_API_KEY,
        "GOOGLE": settings.GOOGLE_API_KEY,
        "TAVILY": settings.TAVILY_API_KEY,
    }
    for name, key in keys.items():
        status = "OK" if key else "MISSING"
        print(f"[*] {name}_API_KEY: {status}")

    yield  # ── server is running ──

    # Graceful shutdown
    workflow_scheduler.stop()
    alert_engine.stop()
    vault_watcher.stop()
    await task_queue.stop_workers()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
)

# Auth middleware (runs before all routes except PUBLIC_PATHS)
app.add_middleware(AuthMiddleware)

workspace_dir = Path(__file__).parent / "workspace"
app.mount("/static", StaticFiles(directory=str(workspace_dir / "static")), name="static")

templates = Jinja2Templates(directory=str(workspace_dir / "templates"))
app.state.templates = templates


# ── Health check (public) ──────────────────────────────────────────────────────
from fastapi import Request


from api.routers.search import router as search_router


@app.get("/health")
async def health(request: Request):
    """Public health endpoint — returns system status."""
    return {
        "status": "ok",
        "vault_indexed": vault_indexer.note_count,
        "queue_size": task_queue.size,
    }


# ── Routers ────────────────────────────────────────────────────────────────────
app.include_router(auth_router)
app.include_router(overview_router)
app.include_router(dashboard_router)
app.include_router(chat_router)
app.include_router(kanban_router)
app.include_router(workflows_router)
app.include_router(agent_factory_router)
app.include_router(skills_factory_router)
app.include_router(projects_router)
app.include_router(knowledge_router)
app.include_router(integrations_router)
app.include_router(notifications_router)
app.include_router(search_router)
app.include_router(marketing_router)
app.include_router(financial_router)
app.include_router(meeting_router)
app.include_router(brainstorm_router)
app.include_router(settings_router)
app.include_router(placeholder_router)

# Business modules
app.include_router(tiktok_router)
app.include_router(news_router)
app.include_router(techresearch_router)
app.include_router(council_router)
app.include_router(trading_router)
app.include_router(revenue_router)
app.include_router(personal_router)



if __name__ == "__main__":
    import socket
    import webbrowser
    import uvicorn

    def _find_free_port(preferred: int) -> int:
        for offset in range(10):
            port = preferred + offset
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                try:
                    s.settimeout(0.1)
                    s.bind(("127.0.0.1", port))
                    return port
                except OSError:
                    continue
        return preferred

    port = _find_free_port(settings.PORT)
    if port != settings.PORT:
        print(f"[warn] port {settings.PORT} busy — using {port}")

    webbrowser.open(f"http://localhost:{port}")
    uvicorn.run("agent_os:app", host="127.0.0.1", port=port, reload=False)

