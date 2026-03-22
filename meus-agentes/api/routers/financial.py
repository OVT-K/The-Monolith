# Ref: fase5-modulos-negocio-configuracoes.docx - Prompt 2 (Financial Router)
import json
import os
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import APIRouter, Request, Query, Body
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from config.settings import settings
from api.services.db import get_workspace_db

router = APIRouter(prefix="/financial", tags=["financial"])

class MRRUpdate(BaseModel):
    mrr: float
    notes: str = ""


@router.get("", response_class=HTMLResponse)
async def financial_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/financial.html",
        context={"active_page": "financial", "page_title": "Painel Financeiro & MRR"},
    )


@router.get("/mrr", response_class=JSONResponse)
async def get_mrr():
    vault_path = settings.VAULT_PATH / "financeiro"
    mrr_file = vault_path / "mrr.md"
    if not mrr_file.exists():
         return {"mrr": 0.0, "notes": ""}
         
    content = mrr_file.read_text(encoding="utf-8")
    lines = content.splitlines()
    mrr = 0.0
    notes = ""
    for line in lines:
         if line.startswith("MRR:"):
              try:
                  mrr = float(line.split(":")[1].strip())
              except ValueError:
                  pass
         elif line.startswith("Notas:"):
              notes = line.split(":", 1)[1].strip()
              
    return {"mrr": mrr, "notes": notes}


@router.post("/mrr", response_class=JSONResponse)
async def update_mrr(payload: MRRUpdate = Body(...)):
    vault_path = settings.VAULT_PATH / "financeiro"
    vault_path.mkdir(parents=True, exist_ok=True)
    mrr_file = vault_path / "mrr.md"
    
    content = f"# Registro Financeiro\nAtualizado em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\nMRR: {payload.mrr}\nNotas: {payload.notes}\n"
    mrr_file.write_text(content, encoding="utf-8")
    return {"status": "success"}


@router.get("/tokens", response_class=JSONResponse)
async def get_tokens_cost(period: str = Query("30d")):
    # For simplification we won't strictly enforce periods on SQLite queries, we'll get all limits
    # and calculate
    db = await get_workspace_db()
    try:
         cur = await db.execute("SELECT agent, project_id, model_used, SUM(tokens_used) as total_tokens FROM tasks WHERE status = 'completed' GROUP BY agent, project_id, model_used")
         rows = await cur.fetchall()
         
         results = []
         total_cost = 0.0
         
         for r in rows:
              agent = r["agent"] or "N/A"
              project = r["project_id"] or "General"
              model = r["model_used"] or "Groq"
              tokens = r["total_tokens"] or 0
              
              cost = 0.0
              if "Groq" in model:
                  # Approximation grouping input/output
                  cost = (tokens / 1000.0) * ((settings.GROQ_PRICE_PER_1K_INPUT + settings.GROQ_PRICE_PER_1K_OUTPUT) / 2)
              else:
                  cost = (tokens / 1000.0) * settings.GEMINI_PRICE_PER_1K
                  
              total_cost += cost
              results.append({
                  "agent": agent,
                  "project": project,
                  "tokens": tokens,
                  "model": model,
                  "cost_usd": round(cost, 5)
              })
              
         return {"breakdown": results, "total_cost_usd": round(total_cost, 4)}
    finally:
         await db.close()


@router.get("/summary", response_class=JSONResponse)
async def get_financial_summary():
    mrr_data = await get_mrr()
    cost_data = await get_tokens_cost()
    
    mrr = mrr_data.get("mrr", 0.0)
    llm_cost = cost_data.get("total_cost_usd", 0.0)
    
    # Approx margin
    margin = mrr - llm_cost
    margin_percent = 0
    if mrr > 0:
         margin_percent = (margin / mrr) * 100
         
    return {
        "mrr": mrr,
        "llm_cost_mes": round(llm_cost, 4),
        "margin_value": round(margin, 2),
        "margin_percent": round(margin_percent, 1)
    }
