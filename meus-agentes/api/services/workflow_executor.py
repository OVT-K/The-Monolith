import asyncio
import json
from typing import List, Dict, Any
from agent_factory import get_agent
from api.services.db import get_workspace_db
from agno.utils.log import logger

class WorkflowExecutor:
    def __init__(self, workflow_id: int):
        self.workflow_id = workflow_id
        self.db = None

    async def run(self):
        self.db = await get_workspace_db()
        try:
            # Fetch workflow
            cursor = await self.db.execute("SELECT * FROM workflows WHERE id = ?", (self.workflow_id,))
            workflow = await cursor.fetchone()
            if not workflow:
                logger.error(f"Workflow {self.workflow_id} not found")
                return

            steps = json.loads(workflow["steps"])
            logger.info(f"Starting workflow {workflow['name']} with {len(steps)} steps")

            for i, step in enumerate(steps):
                await self._update_status(f"Step {i+1}/{len(steps)}: {step}")
                await self._execute_step(step)
                await asyncio.sleep(1) # Small delay for UI feel

            await self._update_status("done")
            await self.db.execute(
                "UPDATE workflows SET status='done', last_run=CURRENT_TIMESTAMP WHERE id=?",
                (self.workflow_id,)
            )
            await self.db.commit()
        except Exception as e:
            logger.error(f"Workflow {self.workflow_id} failed: {e}")
            await self._update_status("error")
            await self.db.execute(
                "UPDATE workflows SET status='error' WHERE id=?",
                (self.workflow_id,)
            )
            await self.db.commit()
        finally:
            if self.db:
                await self.db.close()

    async def _execute_step(self, step_name: str):
        # Basic mapping of step names to agent actions
        # In a real scenario, this would be more dynamic
        if "research" in step_name.lower():
            agent = get_agent("research")
            agent.run(f"General research on: {step_name}")
        elif "summarize" in step_name.lower() or "learning" in step_name.lower():
            agent = get_agent("learning")
            agent.run(f"Summarize previous results for step: {step_name}")
        elif "doc" in step_name.lower():
            agent = get_agent("doc")
            agent.run(f"Document results for step: {step_name}")
        else:
            # Fallback to general QA if unknown
            agent = get_agent("qa")
            agent.run(f"Process step: {step_name}")

    async def _update_status(self, status: str):
        # We use the DB to inform the status, 
        # but in a more advanced version we might use WebSockets/SSE
        pass 
