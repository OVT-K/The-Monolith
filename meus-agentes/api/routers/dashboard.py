import json
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse
from sse_starlette.sse import EventSourceResponse

from api.services.dashboard_service import (
    get_dashboard_stats,
    get_active_agents,
    get_recent_tasks,
    get_recent_workflows,
)

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    """Main dashboard page skeleton. Loads fragments via HTMX."""
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/dashboard.html",
        context={
            "active_page": "dashboard",
            "page_title": "Dashboard",
        },
    )


@router.get("/stats")
async def dashboard_stats(request: Request):
    """Returns JSON/HTML with stats block data."""
    user_id = request.state.user_id
    stats = await get_dashboard_stats(user_id)
    return JSONResponse(content=stats)


@router.get("/agents")
async def dashboard_agents(request: Request):
    """Returns JSON/HTML with active agents limit 10."""
    user_id = request.state.user_id
    agents = await get_active_agents(user_id)
    return JSONResponse(content=agents)


@router.get("/tasks/recent")
async def dashboard_recent_tasks(request: Request):
    """Returns JSON/HTML with recent tasks."""
    user_id = request.state.user_id
    tasks = await get_recent_tasks(user_id)
    return JSONResponse(content={"tasks": tasks})


@router.get("/workflows")
async def dashboard_workflows(request: Request):
    """Returns JSON/HTML with recent workflows."""
    user_id = request.state.user_id
    workflows = await get_recent_workflows(user_id)
    return JSONResponse(content={"workflows": workflows})

