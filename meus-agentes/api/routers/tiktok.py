from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/tiktok", tags=["tiktok"])


@router.get("", response_class=HTMLResponse)
async def tiktok_page(request: Request):
    """TikTok Studio module main page."""
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/tiktok.html",
        context={
            "active_page": "tiktok",
            "page_title": "TikTok Studio",
        },
    )
