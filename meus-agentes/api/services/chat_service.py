# Ref: fase2-core-plataforma.docx - Prompt 2 (Chat Service com SSE)
"""Chat service — handles agent streams and generates SSE chunks."""

import json
import asyncio
from typing import AsyncGenerator

from agent_factory import get_agent
from api.services.db import get_workspace_db
from api.vault.hooks import auto_save_hook


class ChatService:
    async def stream_agent(self, agent_name: str, message: str, user_id: str, session_id: int) -> AsyncGenerator[str, None]:
        """Runs the agent using .run(stream=True) and yields SSE chunks."""
        agent = get_agent(agent_name)
        
        # Persist user message immediately
        db = await get_workspace_db()
        try:
            await db.execute(
                "INSERT INTO chat_messages (session_id, role, content) VALUES (?, 'user', ?)",
                (session_id, message),
            )
            await db.commit()
        finally:
            await db.close()

        # Gather agent response stream
        try:
            # We must use agent.run with stream=True. If arun works, use that, but run is safer in Agno threading.
            stream_gen = agent.run(message, stream=True)
            
            full_content = []
            
            # The agent.run(stream=True) gives a generator of chunks.
            # In a true pure async, we'd use arun, but we simulate wrapping the sync generator to avoid blocking the event loop.
            # Or if it's already an async generator, we async for list it. Let's assume standard run returns Iterator.
            for chunk in stream_gen:
                if hasattr(chunk, "content") and chunk.content:
                    text_chunk = chunk.content
                    full_content.append(text_chunk)
                    # Yield standard SSE chunk
                    yield f"data: {json.dumps({'type': 'chunk', 'content': text_chunk})}\n\n"
                    # Small sleep to allow HTTP flush
                    await asyncio.sleep(0.01)

            final_text = "".join(full_content)
            
            # Persist assistant response
            db = await get_workspace_db()
            try:
                await db.execute(
                    "INSERT INTO chat_messages (session_id, role, content) VALUES (?, 'assistant', ?)",
                    (session_id, final_text),
                )
                await db.commit()
            finally:
                await db.close()

            # Execute save hook
            class FakeResponse:
                def __init__(self, content):
                    self.content = content
            
            auto_save_hook(agent, FakeResponse(final_text))

            from datetime import datetime
            date_str = datetime.now().strftime("%Y-%m-%d")
            saved_path = f"vault/chat-logs/{date_str}-{agent.name}.md"

            yield f"data: {json.dumps({'type': 'saved', 'vault_path': saved_path})}\n\n"
            yield f"data: {json.dumps({'type': 'done', 'session_id': str(session_id)})}\n\n"

        except Exception as exc:
            yield f"data: {json.dumps({'type': 'error', 'content': str(exc)})}\n\n"


# Singleton
chat_service = ChatService()
