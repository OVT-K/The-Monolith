# Ref: fase1-doc-tecnico-prompts-cursor.docx - Prompt 3 (AuthMiddleware)
"""FastAPI middleware that extracts and validates JWT from cookie and injects user context into request.state."""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from api.auth.service import verify_token

# Routes that don't require authentication
PUBLIC_PATHS = {"/auth/login", "/auth/logout", "/health", "/static"}


class AuthMiddleware(BaseHTTPMiddleware):
    """Extract JWT from 'auth_token' cookie and inject user_id/username/role into request.state."""

    async def dispatch(self, request: Request, call_next):
        path = request.url.path

        # Allow public routes without auth
        if any(path.startswith(pub) for pub in PUBLIC_PATHS):
            return await call_next(request)

        token = request.cookies.get("auth_token")
        if not token:
            return JSONResponse(
                {"detail": "Not authenticated — missing auth_token cookie."},
                status_code=401,
            )

        payload = verify_token(token)
        if not payload:
            return JSONResponse(
                {"detail": "Invalid or expired token."},
                status_code=401,
            )

        request.state.user_id = payload["sub"]
        request.state.username = payload["username"]
        request.state.role = payload.get("role", "member")

        return await call_next(request)
