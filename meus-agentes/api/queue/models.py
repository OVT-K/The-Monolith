# Ref: fase1-doc-tecnico-prompts-cursor.docx - Prompt 4 (TaskPayload dataclass)
"""Queue models — TaskPayload dataclass."""

from dataclasses import dataclass, field


@dataclass
class TaskPayload:
    """Represents a task enqueued for agent execution."""

    id: str
    user_id: str
    agent: str
    message: str
    context: dict = field(default_factory=dict)
    retry_count: int = 0
    max_retries: int = 3
    timeout_seconds: int = 300
