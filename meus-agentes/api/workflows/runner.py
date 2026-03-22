# Ref: fase3-workflows-projetos.docx - Prompt 1 (Workflow Runner)
"""Workflow Runner — executa pipelines de agentes assincronamente."""

import asyncio
import json
import uuid
import logging
from datetime import datetime, timezone

from config.settings import settings
from agent_factory import get_agent
from api.services.db import get_workspace_db

logger = logging.getLogger(__name__)


class WorkflowRunner:
    def __init__(self):
        # PubSub queues per run_id for real-time SSE stream
        self._run_queues: dict[str, list[asyncio.Queue]] = {}
        # Simple memory state for pause/resume logic
        self._paused_runs: dict[str, bool] = {}

    def subscribe(self, run_id: str) -> asyncio.Queue:
        q = asyncio.Queue()
        if run_id not in self._run_queues:
            self._run_queues[run_id] = []
        self._run_queues[run_id].append(q)
        return q

    def unsubscribe(self, run_id: str, q: asyncio.Queue) -> None:
        if run_id in self._run_queues and q in self._run_queues[run_id]:
            self._run_queues[run_id].remove(q)
            if not self._run_queues[run_id]:
                del self._run_queues[run_id]

    async def broadcast(self, run_id: str, event_name: str, payload: dict) -> None:
        queues = self._run_queues.get(run_id, [])
        for q in queues:
            await q.put({"event": event_name, "data": payload})

    def pause_run(self, run_id: str):
        """Signals a run to pause at the next step."""
        self._paused_runs[run_id] = True

    async def run(self, run_id: str, workflow_id: str, initial_context: str = "") -> None:
        """Executes the sequence of steps for a given workflow."""
        db = await get_workspace_db()
        try:
            # 1. Fetch workflow steps
            cursor = await db.execute("SELECT config FROM workflows WHERE id = ?", (workflow_id,))
            row = await cursor.fetchone()
            if not row:
                raise ValueError("Workflow not found")
            
            config = json.loads(row[0])
            steps = config.get("steps", [])
            
            # Start run state in DB
            now = datetime.now(timezone.utc).isoformat()
            await db.execute(
                "INSERT INTO workflow_runs (id, workflow_id, status, started_at) VALUES (?, ?, 'running', ?)",
                (run_id, workflow_id, now)
            )
            await db.execute(
                "UPDATE workflows SET status = 'running', last_run = ? WHERE id = ?",
                (now, workflow_id)
            )
            await db.commit()

            # The running context that gets accumulated
            context = f"Initial context: {initial_context}\n"
            
            # Remove any pause flag if restarting
            if run_id in self._paused_runs:
                del self._paused_runs[run_id]

            # 2. Iterate through steps
            for i, step in enumerate(steps):
                # Check pause signal
                if self._paused_runs.get(run_id):
                    await db.execute(
                        "UPDATE workflow_runs SET status = 'paused', context = ? WHERE id = ?",
                        (context, run_id)
                    )
                    await db.execute("UPDATE workflows SET status = 'paused' WHERE id = ?", (workflow_id,))
                    await db.commit()
                    await self.broadcast(run_id, "run.paused", {"step_index": i})
                    return

                agent_name = step.get("agent_name", "task")
                prompt = step.get("prompt", "")
                
                await self.broadcast(run_id, "step.started", {
                    "step": i,
                    "agent": agent_name
                })

                # Retrieve agent and run
                agent = get_agent(agent_name)
                full_prompt = f"Context from previous steps:\n{context}\n\nCurrent Task:\n{prompt}"
                
                # We do a basic run (blocking but wrapped lightly or assume arun)
                # For Phase 3, standard response .content extraction
                response = agent.run(full_prompt)
                content = response.content if hasattr(response, "content") else str(response)

                # Accumulate context
                context += f"\n--- Output of {agent_name} (Step {i}) ---\n{content}\n"

                await self.broadcast(run_id, "step.done", {
                    "step": i,
                    "agent": agent_name,
                    "result": content[:200] + "..." # Truncated preview
                })

            # 3. Finalize run and save to vault
            now_done = datetime.now(timezone.utc).isoformat()
            await db.execute(
                "UPDATE workflow_runs SET status = 'done', completed_at = ?, context = ? WHERE id = ?",
                (now_done, context, run_id)
            )
            await db.execute("UPDATE workflows SET status = 'idle' WHERE id = ?", (workflow_id,))
            await db.commit()

            # Save full log into Vault
            workflow_name = config.get("name", "workflow")
            date_str = datetime.now().strftime("%Y-%m-%d_%H%M%S")
            vault_dir = settings.VAULT_PATH / "workflows"
            vault_dir.mkdir(parents=True, exist_ok=True)
            log_path = vault_dir / f"{workflow_name}-{date_str}.md"
            
            with open(log_path, "w", encoding="utf-8") as f:
                f.write(f"# Workflow Run: {workflow_name}\n\n{context}")

            await self.broadcast(run_id, "run.done", {"vault_path": str(log_path)})

        except Exception as exc:
            logger.error(f"Workflow run failed: {exc}")
            now = datetime.now(timezone.utc).isoformat()
            await db.execute(
                "UPDATE workflow_runs SET status = 'error', completed_at = ? WHERE id = ?",
                (now, run_id)
            )
            await db.execute("UPDATE workflows SET status = 'error' WHERE id = ?", (workflow_id,))
            await db.commit()
            await self.broadcast(run_id, "step.error", {"error": str(exc)})
        finally:
            await db.close()


# Singleton
runner = WorkflowRunner()
