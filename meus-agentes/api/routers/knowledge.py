# Ref: fase4-conhecimento-integracoes-factories.docx - Prompt 1 (Base de Conhecimento rotas)
from fastapi import APIRouter, Request, Query, Body
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from api.services.knowledge_service import knowledge_service

router = APIRouter(prefix="/knowledge", tags=["knowledge"])

class NoteUpdate(BaseModel):
    content: str


@router.get("", response_class=HTMLResponse)
async def knowledge_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/knowledge.html",
        context={"active_page": "knowledge", "page_title": "Base de Conhecimento"},
    )


@router.get("/search", response_class=JSONResponse)
async def knowledge_search(q: str = Query(""), types: str = Query("notes"), limit: int = Query(10)):
    type_list = types.split(",")
    results = await knowledge_service.search(q, type_list, limit)
    return {"results": results}


@router.get("/note", response_class=JSONResponse)
def get_note(path: str = Query(...)):
    note_data = knowledge_service.get_note(path)
    if "error" in note_data:
        return JSONResponse(status_code=404, content=note_data)
    return note_data


@router.put("/note", response_class=JSONResponse)
def save_note(path: str = Query(...), payload: NoteUpdate = Body(...)):
    success = knowledge_service.save_note(path, payload.content)
    if not success:
        return JSONResponse(status_code=400, content={"error": "Failed to save note"})
    return {"status": "saved"}


@router.get("/graph", response_class=JSONResponse)
def get_graph(focus: str = Query(None), depth: int = Query(1)):
    # Since operations inside the graph generator are mostly synchronous file checks:
    graph_data = knowledge_service.get_graph(focus, depth)
    return graph_data


@router.get("/timeline", response_class=JSONResponse)
def get_timeline(limit: int = Query(20)):
    timeline_data = knowledge_service.get_timeline(limit)
    return {"timeline": timeline_data}
