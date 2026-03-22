from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/trading", tags=["trading"])


@router.get("", response_class=HTMLResponse)
async def trading_page(request: Request):
    """Trading Intelligence module main page."""
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/trading.html",
        context={
            "active_page": "trading",
            "page_title": "Trading Intelligence",
        },
    )
