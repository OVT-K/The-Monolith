# Ref: fase3-workflows-projetos.docx - Prompt 3 (Busca Global)
from fastapi import APIRouter, Request, Query
from fastapi.responses import JSONResponse

from api.services.db import get_workspace_db
from api.vault.indexer import vault_indexer

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_class=JSONResponse)
async def global_search(request: Request, q: str = Query(""), types: str = Query("notes,tasks,sessions")):
    """Buscador global híbrido: LanceDB (notas) + SQLite (tarefas e chats)."""
    user_id = request.state.user_id
    if not q or len(q) < 2:
        return {"results": []}

    results = []
    type_list = types.split(",")

    # 1. Buscar Notas (Vector DB)
    if "notes" in type_list:
        try:
            # LanceDB vector search logic abstracted by indexer
            notes = await vault_indexer.search(q, limit=5)
            for note in notes:
                results.append({
                    "type": "note",
                    "title": note.get("title", "Nota Desconhecida"),
                    "path_or_id": note["path"],
                    "excerpt": note.get("content", "")[:120] + "...",
                    "score": note.get("_distance", 1.0) # Lower is better in l2 usually
                })
        except Exception as exc:
            print(f"[Search Engine] LanceDB fail: {exc}")

    db = await get_workspace_db()
    try:
        query_pattern = f"%{q}%"
        
        # 2. Buscar Tarefas (SQLite LIKE)
        if "tasks" in type_list:
            cursor = await db.execute(
                "SELECT id, title, description FROM tasks WHERE user_id = ? AND (title LIKE ? OR description LIKE ?) LIMIT 5",
                (user_id, query_pattern, query_pattern)
            )
            tasks = await cursor.fetchall()
            for t in tasks:
                results.append({
                    "type": "task",
                    "title": t["title"],
                    "path_or_id": t["id"],
                    "excerpt": (t["description"] or "")[:120] + "...",
                    "score": 0.5 # Exact match fake score
                })

        # 3. Buscar Sessões (SQLite chats limit)
        if "sessions" in type_list:
            cursor = await db.execute(
                "SELECT s.id, s.agent_name, m.content FROM chat_sessions s JOIN chat_messages m ON s.id = m.session_id WHERE s.user_id = ? AND m.content LIKE ? GROUP BY s.id LIMIT 5",
                (user_id, query_pattern)
            )
            sessions = await cursor.fetchall()
            for s in sessions:
                results.append({
                    "type": "session",
                    "title": f"Chat with {s['agent_name']}",
                    "path_or_id": str(s["id"]),
                    "excerpt": (s["content"] or "")[:120] + "...",
                    "score": 0.5
                })
                
    finally:
        await db.close()

    # Sort results implicitly by type then score/relevance (very naive sorting for demo)
    return {"results": results}
