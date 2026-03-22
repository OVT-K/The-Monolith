from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/module", tags=["placeholder"])

PLACEHOLDER_MODULES = {
    "marketing": ("Marketing", "campaign", "Crie e gerencie conteúdo para Instagram, TikTok e X.", "Fases 4-5"),
    "financeiro": ("Financeiro", "payments", "MRR, métricas de receita e análise financeira por projeto.", "Fase 4"),
    "webdesign": ("WebDesign", "palette", "Ferramentas de design e geração de assets visuais.", "Fase 5"),
    "ai-meeting": ("AI Meeting", "groups", "Chat simultâneo entre múltiplos agentes de IA.", "Fase 5"),
    "brainstorm": ("Brainstorm", "lightbulb", "Board colaborativo de ideias com agentes.", "Fase 5"),
}


@router.get("/{module_slug}", response_class=HTMLResponse)
async def placeholder_page(request: Request, module_slug: str):
    if module_slug not in PLACEHOLDER_MODULES:
        return HTMLResponse("Módulo não encontrado.", status_code=404)

    name, icon, description, phase = PLACEHOLDER_MODULES[module_slug]
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/placeholder.html",
        context={
            "active_page": module_slug,
            "page_title": name,
            "module_name": name,
            "module_icon": icon,
            "module_description": description,
            "module_phase": phase,
        },
    )
