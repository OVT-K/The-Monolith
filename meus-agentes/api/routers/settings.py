# Ref: fase5-modulos-negocio-configuracoes.docx - Prompt 4 (Settings & Export)
import io
import json
import csv
import shutil
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Request, Body, Header
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from pydantic import BaseModel

from config.settings import settings
from api.services.db import get_workspace_db

router = APIRouter(prefix="/settings", tags=["settings"])

class SettingsUpdate(BaseModel):
    user_id: str
    theme: str
    llm_model: str
    auto_save_log: bool

@router.get("", response_class=HTMLResponse)
async def settings_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="modules/settings.html",
        context={"active_page": "settings", "page_title": "Configurações da Plataforma"},
    )

@router.get("/user", response_class=JSONResponse)
async def get_settings(user_id: str = "sys-admin-default"):
    db = await get_workspace_db()
    try:
         cur = await db.execute("SELECT * FROM user_settings WHERE user_id = ?", (user_id,))
         row = await cur.fetchone()
         if row:
              return dict(row)
         # Default mock
         return {
             "theme": "dark", "llm_model": "Groq", "auto_save_log": True
         }
    finally:
         await db.close()

@router.put("/user", response_class=JSONResponse)
async def update_settings(payload: SettingsUpdate = Body(...)):
    db = await get_workspace_db()
    try:
         # Upsert
         cur = await db.execute("SELECT id FROM user_settings WHERE user_id = ?", (payload.user_id,))
         row = await cur.fetchone()
         
         if row:
             await db.execute(
                 "UPDATE user_settings SET theme=?, llm_model=?, auto_save_log=? WHERE user_id=?",
                 (payload.theme, payload.llm_model, int(payload.auto_save_log), payload.user_id)
             )
         else:
             await db.execute(
                 "INSERT INTO user_settings (user_id, theme, llm_model, auto_save_log) VALUES (?, ?, ?, ?)",
                 (payload.user_id, payload.theme, payload.llm_model, int(payload.auto_save_log))
             )
         await db.commit()
         
         headers = {}
         if row and dict(row).get("theme") != payload.theme:
              headers["HX-Trigger"] = "theme-changed"
              
         return JSONResponse(content={"status": "updated"}, headers=headers)
    finally:
         await db.close()


@router.get("/export")
async def export_data(type: str = "tasks", format: str = "csv"):
    """
    Exports system data out of the SQLite.
    Supports CSV and JSON.
    """
    db = await get_workspace_db()
    try:
         if type not in ["tasks", "sessions", "workflows"]:
              return JSONResponse(status_code=400, content={"error": "Invalid type"})
              
         cur = await db.execute(f"SELECT * FROM {type}")
         rows = await cur.fetchall()
         
         if format == "json":
              data = [dict(r) for r in rows]
              # Return as downloadable json
              byte_stream = io.BytesIO(json.dumps(data, indent=2).encode('utf-8'))
              return StreamingResponse(
                  byte_stream, 
                  media_type="application/json", 
                  headers={"Content-Disposition": f"attachment; filename=export_{type}.json"}
              )
              
         elif format == "csv":
              if not rows:
                  byte_stream = io.BytesIO(b"No data\n")
              else:
                  output = io.StringIO()
                  writer = csv.DictWriter(output, fieldnames=rows[0].keys())
                  writer.writeheader()
                  for row in rows:
                       writer.writerow(dict(row))
                  byte_stream = io.BytesIO(output.getvalue().encode('utf-8'))
                  
              return StreamingResponse(
                  byte_stream, 
                  media_type="text/csv", 
                  headers={"Content-Disposition": f"attachment; filename=export_{type}.csv"}
              )
              
    finally:
         await db.close()

         
@router.post("/backup", response_class=JSONResponse)
async def manual_backup():
    """Manually triggers the backup logic usually reserved for the APScheduler"""
    try:
        backup_dir = Path("backup") / datetime.now().strftime("%Y-%m-%d")
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        # copy workspace
        if Path("workspace.db").exists():
             shutil.copy("workspace.db", backup_dir / "workspace.db")
        if Path("agno.db").exists():
             shutil.copy("agno.db", backup_dir / "agno.db")
             
        return {"status": "backed_up", "path": str(backup_dir)}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
