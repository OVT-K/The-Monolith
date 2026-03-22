from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/council", tags=["council"])


@router.get("", response_class=HTMLResponse)
async def council_page(request: Request):
    """The Council module main page."""
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/council.html",
        context={
            "active_page": "council",
            "page_title": "The Council",
        },
    )
