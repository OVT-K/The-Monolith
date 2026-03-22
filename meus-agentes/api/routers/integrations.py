# Ref: fase4-conhecimento-integracoes-factories.docx - Prompt 2 (Integrations Router)
from fastapi import APIRouter, Request, Query
from fastapi.responses import HTMLResponse, JSONResponse

from api.services.db import get_workspace_db

router = APIRouter(prefix="/integrations", tags=["integrations"])


@router.get("", response_class=HTMLResponse)
async def integrations_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/integrations.html",
        context={"active_page": "integrations", "page_title": "Integrations Factory"},
    )


@router.get("/logs", response_class=JSONResponse)
async def get_logs(limit: int = Query(50)):
    db = await get_workspace_db()
    try:
        cursor = await db.execute("SELECT * FROM integration_logs ORDER BY id DESC LIMIT ?", (limit,))
        logs = [dict(r) for r in await cursor.fetchall()]
        return {"logs": logs}
    finally:
        await db.close()


@router.get("/alerts", response_class=JSONResponse)
async def get_alerts(limit: int = Query(20)):
    db = await get_workspace_db()
    try:
        cursor = await db.execute("SELECT * FROM integration_alerts ORDER BY id DESC LIMIT ?", (limit,))
        alerts = [dict(r) for r in await cursor.fetchall()]
        return {"alerts": alerts}
    finally:
        await db.close()


@router.get("/map", response_class=JSONResponse)
async def get_map():
    db = await get_workspace_db()
    try:
        # Simplistic grouping mapping agents to what integrations they called
        cursor = await db.execute("SELECT agent, integration, COUNT(*) as usages FROM integration_logs GROUP BY agent, integration")
        rows = await cursor.fetchall()
        
        mapping = {}
        for r in rows:
            a = r["agent"]
            i = r["integration"]
            if a not in mapping:
                mapping[a] = []
            mapping[a].append({"integration": i, "usages": r["usages"]})
            
        return {"map": mapping}
    finally:
        await db.close()


@router.post("/{integration_id}/test", response_class=JSONResponse)
async def test_integration(integration_id: str):
    # This is a mock response, normally we would load the wrapper and dynamically ping.
    if integration_id == "mock":
         return {"status": "success", "latency": 150}
    return {"status": "error", "message": "Method not fully implemented dynamically"}
