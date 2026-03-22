from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from agent_factory import all_agents, get_categorized_agents

router = APIRouter(tags=["overview"])


@router.get("/", response_class=HTMLResponse)
async def overview_page(request: Request):
    agents = all_agents()
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/overview.html",
        context={"active_page": "overview", "page_title": "Visão Geral", "agents": agents, "categorized_agents": get_categorized_agents()},
    )
