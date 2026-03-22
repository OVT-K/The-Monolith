from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/personal", tags=["personal"])


@router.get("", response_class=HTMLResponse)
async def personal_page(request: Request):
    """Vida Pessoal module main page."""
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/personal.html",
        context={
            "active_page": "personal",
            "page_title": "Vida Pessoal",
        },
    )
