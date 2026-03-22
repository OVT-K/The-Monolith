# Ref: fase4-conhecimento-integracoes-factories.docx - Prompt 4 (Skills Factory Rotas)
from fastapi import APIRouter, Request, Body
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from api.services.skills_service import skills_service

router = APIRouter(prefix="/factory/skills", tags=["skills-factory"])

class SkillCreate(BaseModel):
    name: str
    type: str
    content: str


class SkillAssociate(BaseModel):
    agent_id: str
    skill_name: str
    skill_type: str


@router.get("", response_class=HTMLResponse)
async def skills_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/skills_factory.html",
        context={"active_page": "skills_factory", "page_title": "Skills Factory"},
    )


@router.get("/list", response_class=JSONResponse)
def get_skills_list():
    data = skills_service.list_skills()
    return data


@router.post("", response_class=JSONResponse)
def create_skill(payload: SkillCreate = Body(...)):
    res = skills_service.create_skill(payload.name, payload.type, payload.content)
    if not res:
         return JSONResponse(status_code=400, content={"error": "Invalid type"})
    return {"status": "created", "path": res}


@router.post("/associate", response_class=JSONResponse)
def associate_skill(payload: SkillAssociate = Body(...)):
    success, msg = skills_service.associate_skill(payload.agent_id, payload.skill_name, payload.skill_type)
    if not success:
         return JSONResponse(status_code=400, content={"error": msg})
    return {"status": "associated", "message": msg}


@router.get("/library", response_class=JSONResponse)
def get_library():
    lib = skills_service.get_library()
    return {"library": lib}
