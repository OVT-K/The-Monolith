from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/techresearch", tags=["techresearch"])


@router.get("", response_class=HTMLResponse)
async def techresearch_page(request: Request):
    """Tech Research module main page."""
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/techresearch.html",
        context={
            "active_page": "techresearch",
            "page_title": "Tech Research",
        },
    )
