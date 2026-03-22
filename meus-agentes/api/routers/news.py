from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/news", tags=["news"])


@router.get("", response_class=HTMLResponse)
async def news_page(request: Request):
    """News Intelligence module main page."""
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/news.html",
        context={
            "active_page": "news",
            "page_title": "News Intelligence",
        },
    )
