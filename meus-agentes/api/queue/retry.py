# Ref: fase1-doc-tecnico-prompts-cursor.docx - Prompt 4 (RetryPolicy)
"""Retry policy — exponential-style backoff for failed tasks."""

from api.queue.models import TaskPayload


_BACKOFF = [5, 30, 120]  # seconds for retries 0, 1, 2


def should_retry(payload: TaskPayload) -> bool:
    """Return True if the task has remaining retry attempts."""
    return payload.retry_count < payload.max_retries


def backoff_seconds(retry_count: int) -> int:
    """Return wait time in seconds before next retry: 5s, 30s, 120s."""
    if retry_count < len(_BACKOFF):
        return _BACKOFF[retry_count]
    return _BACKOFF[-1]
