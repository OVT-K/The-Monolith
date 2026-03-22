from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/revenue", tags=["revenue"])


@router.get("", response_class=HTMLResponse)
async def revenue_page(request: Request):
    """Revenue Intelligence module main page."""
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/revenue.html",
        context={
            "active_page": "revenue",
            "page_title": "Revenue Intelligence",
        },
    )
