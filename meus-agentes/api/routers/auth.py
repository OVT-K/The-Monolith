# Ref: fase1-doc-tecnico-prompts-cursor.docx - Prompt 3 (auth router)
"""Auth router — login, logout, /me endpoints."""

from fastapi import APIRouter, Response, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse

from api.auth.models import LoginRequest
from api.auth.service import login

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Render the login page UI."""
    return request.app.state.templates.TemplateResponse(
        request=request, name="login.html", context={}
    )


@router.post("/login")
async def auth_login(data: LoginRequest, response: Response):
    """Authenticate user and set HttpOnly JWT cookie."""
    token = await login(data.username, data.password)
    if not token:
        raise HTTPException(status_code=401, detail="Invalid username or password.")

    response.set_cookie(
        key="auth_token",
        value=token,
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 7,  # 7 days in seconds
    )
    return {"status": "ok", "message": "Logged in."}


@router.post("/logout")
async def auth_logout(response: Response):
    """Clear the auth cookie."""
    response.delete_cookie("auth_token")
    return {"status": "ok", "message": "Logged out."}


@router.get("/me")
async def auth_me(request: Request):
    """Return authenticated user info from request.state."""
    return {
        "user_id": request.state.user_id,
        "username": request.state.username,
        "role": request.state.role,
    }
