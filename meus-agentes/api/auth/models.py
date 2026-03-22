# Ref: fase1-doc-tecnico-prompts-cursor.docx - Seção 1 (Schema users / sessions)
"""Auth models — Pydantic schemas for users and sessions."""

from pydantic import BaseModel
from typing import Optional


class UserBase(BaseModel):
    username: str
    role: str = "member"


class UserCreate(UserBase):
    password: str


class UserOut(UserBase):
    id: str
    created_at: str


class SessionOut(BaseModel):
    id: str
    user_id: str
    expires_at: str
    created_at: str


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenPayload(BaseModel):
    sub: str          # user_id
    username: str
    role: str
    exp: Optional[int] = None
