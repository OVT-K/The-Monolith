# Ref: fase1-doc-tecnico-prompts-cursor.docx - Seção 2 (Schema completo workspace.db)
"""Database helpers — aiosqlite connection and schema bootstrap."""

import aiosqlite
from pathlib import Path
from config.settings import settings

_workspace_db_path = Path(settings.DB_FILE)


async def get_workspace_db() -> aiosqlite.Connection:
    """Open a WAL-mode aiosqlite connection. Caller must close."""
    db = await aiosqlite.connect(str(_workspace_db_path))
    db.row_factory = aiosqlite.Row
    await db.execute("PRAGMA journal_mode=WAL")
    await db.execute("PRAGMA foreign_keys=ON")
    return db


async def init_workspace_db() -> None:
    """Create all required tables if they do not yet exist."""
    await init_postgres_db()
    db = await get_workspace_db()
    try:
        await db.executescript("""
            -- ── Users & Sessions ─────────────────────────────────────────────
            CREATE TABLE IF NOT EXISTS users (
                id          TEXT PRIMARY KEY,
                username    TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role        TEXT NOT NULL DEFAULT 'member',
                created_at  TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS sessions (
                id          TEXT PRIMARY KEY,
                user_id     TEXT NOT NULL REFERENCES users(id),
                token_hash  TEXT NOT NULL,
                expires_at  TEXT NOT NULL,
                created_at  TEXT NOT NULL
            );

            -- ── Tasks (Kanban) ────────────────────────────────────────────────
            CREATE TABLE IF NOT EXISTS tasks (
                id          TEXT PRIMARY KEY,
                user_id     TEXT NOT NULL DEFAULT 'default',
                agent       TEXT NOT NULL DEFAULT '',
                title       TEXT NOT NULL,
                description TEXT DEFAULT '',
                project     TEXT DEFAULT '',
                priority    TEXT DEFAULT 'medium' CHECK(priority IN ('high','medium','low')),
                status      TEXT DEFAULT 'pending' CHECK(status IN ('pending','running','done','error')),
                result      TEXT DEFAULT '',
                vault_path  TEXT DEFAULT '',
                tokens_used INTEGER DEFAULT 0,
                model_used  TEXT DEFAULT '',
                created_at  TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
            );

            -- ── Workflows ────────────────────────────────────────────────────
            CREATE TABLE IF NOT EXISTS workflows (
                id          TEXT PRIMARY KEY,
                user_id     TEXT NOT NULL DEFAULT 'default',
                name        TEXT NOT NULL,
                steps       TEXT DEFAULT '[]',
                schedule    TEXT DEFAULT NULL,
                status      TEXT DEFAULT 'idle',
                last_run    TEXT,
                created_at  TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS workflow_runs (
                id           TEXT PRIMARY KEY,
                workflow_id  TEXT NOT NULL REFERENCES workflows(id),
                user_id      TEXT NOT NULL DEFAULT 'default',
                status       TEXT DEFAULT 'running',
                current_step INTEGER DEFAULT 0,
                context      TEXT DEFAULT '{}',
                started_at   TEXT NOT NULL DEFAULT (datetime('now')),
                finished_at  TEXT
            );

            -- ── Notifications ────────────────────────────────────────────────
            CREATE TABLE IF NOT EXISTS notifications (
                id          TEXT PRIMARY KEY,
                user_id     TEXT NOT NULL DEFAULT 'default',
                type        TEXT NOT NULL,
                title       TEXT NOT NULL,
                body        TEXT DEFAULT '',
                read        INTEGER DEFAULT 0,
                created_at  TEXT NOT NULL DEFAULT (datetime('now'))
            );

            -- ── Integrations ─────────────────────────────────────────────────
            CREATE TABLE IF NOT EXISTS integrations (
                id          TEXT PRIMARY KEY,
                user_id     TEXT NOT NULL DEFAULT 'default',
                name        TEXT NOT NULL UNIQUE,
                type        TEXT NOT NULL,
                config      TEXT DEFAULT '{}',
                status      TEXT DEFAULT 'disconnected',
                updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
            );

            -- ── Agent Roots (scanner) ────────────────────────────────────────
            CREATE TABLE IF NOT EXISTS agent_roots (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                path        TEXT NOT NULL UNIQUE,
                label       TEXT DEFAULT '',
                active      INTEGER DEFAULT 1,
                last_scan   TEXT,
                agents_found INTEGER DEFAULT 0,
                created_at  TEXT NOT NULL DEFAULT (datetime('now'))
            );

            -- ── Chat sessions & messages ──────────────────────────────────────
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_name  TEXT NOT NULL,
                user_id     TEXT DEFAULT 'default',
                created_at  TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS chat_messages (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id  INTEGER REFERENCES chat_sessions(id),
                role        TEXT NOT NULL CHECK(role IN ('user','assistant')),
                content     TEXT NOT NULL,
                vault_source TEXT DEFAULT '',
                created_at  TEXT NOT NULL DEFAULT (datetime('now'))
            );

            -- ── User settings ─────────────────────────────────────────────────
            CREATE TABLE IF NOT EXISTS user_settings (
                user_id             TEXT PRIMARY KEY,
                llm_model           TEXT DEFAULT 'groq',
                auto_save_log       INTEGER DEFAULT 1,
                auto_save_toast     INTEGER DEFAULT 1,
                auto_save_summary   INTEGER DEFAULT 1,
                streaming_default   INTEGER DEFAULT 1,
                theme               TEXT DEFAULT 'dark',
                notification_types  TEXT DEFAULT '["task_done","task_error","vault_saved"]',
                updated_at          TEXT NOT NULL DEFAULT (datetime('now'))
            );
        """)
        # 11. integration_logs
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS integration_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent TEXT NOT NULL,
                integration TEXT NOT NULL,
                action TEXT NOT NULL,
                latency_ms INTEGER NOT NULL,
                status_code INTEGER NOT NULL,
                error TEXT,
                payload TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # 12. integration_alerts
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS integration_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                integration TEXT NOT NULL,
                rule_name TEXT NOT NULL,
                message TEXT NOT NULL,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # 13. user_settings
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS user_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                llm_model TEXT DEFAULT 'Groq',
                theme TEXT DEFAULT 'dark',
                auto_save_log BOOLEAN DEFAULT 1,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # 14. ALTER `tasks` table for financial telemetry safely
        try:
             await db.execute("ALTER TABLE tasks ADD COLUMN tokens_used INTEGER DEFAULT 0")
             await db.execute("ALTER TABLE tasks ADD COLUMN model_used TEXT DEFAULT 'Unknown'")
        except Exception:
             # Ignores if column already exists
             pass

        await db.commit()
    finally:
        await db.close()

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Float
from datetime import datetime, timezone
import json

DATABASE_URL = getattr(settings, "DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/postgres")

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

Base = declarative_base()

class User(Base):
    __tablename__ = "users_sqla"
    id = Column(String, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class AgentConfig(Base):
    __tablename__ = "agent_configs"
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    system_prompt = Column(Text, default="")
    llm_model = Column(String, default="gpt-4")
    temperature = Column(Float, default=0.7)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class Workflow(Base):
    __tablename__ = "workflows_sqla"
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text, default="")
    user_id = Column(String, ForeignKey("users_sqla.id"))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    nodes = relationship("WorkflowNode", back_populates="workflow", cascade="all, delete-orphan")
    edges = relationship("WorkflowEdge", back_populates="workflow", cascade="all, delete-orphan")
    logs = relationship("ExecutionLog", back_populates="workflow", cascade="all, delete-orphan")

class WorkflowNode(Base):
    __tablename__ = "workflow_nodes"
    id = Column(String, primary_key=True)
    workflow_id = Column(String, ForeignKey("workflows_sqla.id"), nullable=False)
    agent_id = Column(String, nullable=True) # ID of AgentConfig or basic agent name
    position_x = Column(Float, default=0.0)
    position_y = Column(Float, default=0.0)
    node_type = Column(String, nullable=False) # trigger, agent, output

    workflow = relationship("Workflow", back_populates="nodes")

class WorkflowEdge(Base):
    __tablename__ = "workflow_edges"
    id = Column(String, primary_key=True)
    workflow_id = Column(String, ForeignKey("workflows_sqla.id"), nullable=False)
    source_node_id = Column(String, ForeignKey("workflow_nodes.id"), nullable=False)
    target_node_id = Column(String, ForeignKey("workflow_nodes.id"), nullable=False)

    workflow = relationship("Workflow", back_populates="edges")

class ExecutionLog(Base):
    __tablename__ = "execution_logs"
    id = Column(String, primary_key=True)
    workflow_id = Column(String, ForeignKey("workflows_sqla.id"), nullable=False)
    status = Column(String, default="pending") # pending, running, success, failed
    logs_json = Column(Text, default="[]")
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)

    workflow = relationship("Workflow", back_populates="logs")

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

async def init_postgres_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
