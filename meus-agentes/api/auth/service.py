# Ref: fase1-doc-tecnico-prompts-cursor.docx - Prompt 3 (Auth service)
"""Auth service — password hashing, JWT creation/verification, user management."""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
import jwt
import aiosqlite

from config.settings import settings
from api.services.db import get_workspace_db


def hash_password(password: str) -> str:
    """Hash a plaintext password with bcrypt."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    """Verify a plaintext password against its bcrypt hash."""
    return bcrypt.checkpw(password.encode(), hashed.encode())


def create_token(user_id: str, username: str, role: str) -> str:
    """Generate a signed JWT with 7-day expiry."""
    exp = datetime.now(timezone.utc) + timedelta(days=settings.JWT_EXPIRY_DAYS)
    payload = {
        "sub": user_id,
        "username": username,
        "role": role,
        "exp": exp,
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")


def verify_token(token: str) -> Optional[dict]:
    """Decode and verify a JWT. Returns payload dict or None if invalid/expired."""
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None


async def get_user_by_username(username: str) -> Optional[dict]:
    """Fetch a user row by username."""
    db = await get_workspace_db()
    try:
        cursor = await db.execute(
            "SELECT id, username, password_hash, role, created_at FROM users WHERE username = ?",
            (username,),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None
    finally:
        await db.close()


async def create_user(username: str, password: str, role: str = "member") -> dict:
    """Create a new user. Raises ValueError if username already taken."""
    existing = await get_user_by_username(username)
    if existing:
        raise ValueError(f"Username '{username}' already taken.")
    user_id = str(uuid.uuid4())
    pw_hash = hash_password(password)
    now = datetime.now(timezone.utc).isoformat()
    db = await get_workspace_db()
    try:
        await db.execute(
            "INSERT INTO users (id, username, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
            (user_id, username, pw_hash, role, now),
        )
        await db.commit()
    finally:
        await db.close()
    return {"id": user_id, "username": username, "role": role, "created_at": now}


async def login(username: str, password: str) -> Optional[str]:
    """Attempt login. Returns signed JWT on success, None otherwise."""
    user = await get_user_by_username(username)
    if not user:
        return None
    if not verify_password(password, user["password_hash"]):
        return None
    return create_token(user["id"], user["username"], user["role"])


async def ensure_default_admin() -> None:
    """Create the default 'admin' user if no users exist yet."""
    db = await get_workspace_db()
    try:
        cursor = await db.execute("SELECT COUNT(*) FROM users")
        row = await cursor.fetchone()
        count = row[0]
    finally:
        await db.close()
    if count == 0:
        await create_user("admin", "admin123", role="admin")
        print("[*] Default admin created (username: admin, password: admin123)")
