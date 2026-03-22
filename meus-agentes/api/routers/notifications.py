# Ref: fase2-core-plataforma.docx - Prompt 4 (Rotas notificacoes)
import json
import asyncio
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sse_starlette.sse import EventSourceResponse

from api.services.notification_service import notification_service

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("")
async def list_notifications(request: Request):
    """GET /notifications - fetch unread notifications."""
    user_id = request.state.user_id
    notifs = await notification_service.get_unread(user_id)
    return JSONResponse(content={"notifications": notifs})


@router.put("/{notif_id}/read")
async def mark_notification_read(request: Request, notif_id: str):
    """PUT /{id}/read - mark a notification as read."""
    user_id = request.state.user_id
    await notification_service.mark_read(user_id, notif_id)
    return {"status": "ok"}


@router.put("/read-all")
async def mark_all_notifications_read(request: Request):
    """PUT /read-all - mark all unread notifications as read."""
    user_id = request.state.user_id
    await notification_service.mark_all_read(user_id)
    return {"status": "ok"}


@router.get("/events")
async def sse_notifications(request: Request):
    """GET /events/notifications (SSE) - real-time notifications stream."""
    user_id = request.state.user_id
    queue = notification_service.subscribe(user_id)

    async def event_generator():
        try:
            while True:
                if await request.is_disconnected():
                    break
                try:
                    event_data = await asyncio.wait_for(queue.get(), timeout=1.0)
                    yield {
                        "event": event_data["event"],
                        "data": json.dumps(event_data["data"])
                    }
                except asyncio.TimeoutError:
                    # Send a keep-alive ping to keep connection open
                    yield {"event": "ping", "data": ""}
        finally:
            notification_service.unsubscribe(user_id, queue)

    return EventSourceResponse(event_generator())
