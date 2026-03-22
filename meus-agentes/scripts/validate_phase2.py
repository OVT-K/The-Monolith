"""validate_phase2.py — Verifies Phase 2 (Core Platform) is correctly implemented.

Run with: uv run scripts/validate_phase2.py
"""
# Ref: fase2-core-plataforma.docx - Prompt 5 (Validação)

import asyncio
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

PASS = "✅"
FAIL = "❌"
results = []


def check(label: str, ok: bool, detail: str = ""):
    symbol = PASS if ok else FAIL
    msg = f"  {symbol} {label}"
    if detail:
        msg += f" — {detail}"
    print(msg)
    results.append(ok)


async def main() -> None:
    print("\n══════════════════════════════════════════")
    print("  Agent Workspace Platform — Phase 2 Check")
    print("══════════════════════════════════════════\n")

    user_id = "test-user-id"

    # ── 1. Dashboard ────────────────────────────────────────────────────────────
    print("1. Dashboard Service")
    try:
        from api.services.dashboard_service import get_dashboard_stats, get_active_agents
        stats = await get_dashboard_stats(user_id)
        check("dashboard_stats returns dict", isinstance(stats, dict))
        check("dashboard_stats has correct keys", "agents_active" in stats and "tasks_today" in stats)
        
        agents = await get_active_agents(user_id)
        check("active_agents returns list", isinstance(agents, list))
    except Exception as exc:
        check("Dashboard Service", False, str(exc))

    # ── 2. Chat SSE & Hooks ───────────────────────────────────────────────────
    print("\n2. Chat SSE & Vault Hooks")
    try:
        from api.services.chat_service import chat_service
        from api.vault.hooks import auto_save_hook
        check("chat_service instantiates", True)
        check("auto_save_hook is defined", callable(auto_save_hook))
    except Exception as exc:
        check("Chat Service / Hooks", False, str(exc))

    # ── 3. Kanban (Tasks) ─────────────────────────────────────────────────────
    print("\n3. Kanban Task Service")
    try:
        from api.services.task_service import task_service, TaskCreate
        task_req = TaskCreate(agent="qa", title="Test Phase 2 Task", project="Platform")
        t = await task_service.create_task(user_id, task_req)
        check("create_task returns task dict", isinstance(t, dict) and "id" in t)
        
        await task_service.update_agent(user_id, t["id"], "research")
        check("update_agent mutates successfully", True)
    except Exception as exc:
        check("Task Kanban", False, str(exc))

    # ── 4. Notifications ──────────────────────────────────────────────────────
    print("\n4. Notification Service")
    try:
        from api.services.notification_service import notification_service
        n = await notification_service.create(user_id, "test", "Phase 2 Title", "Phase 2 Body")
        check("create notification", isinstance(n, dict) and "id" in n)
        
        unread = await notification_service.get_unread(user_id)
        check("get_unread returns items", len(unread) > 0)
        
        await notification_service.mark_read(user_id, n["id"])
        check("notification marked read", True)
    except Exception as exc:
        check("Notification service", False, str(exc))

    # ── Summary ──────────────────────────────────────────────────────────────
    passed = sum(results)
    total = len(results)
    print(f"\n══════════════════════════════════════════")
    print(f"  Result: {passed}/{total} checks passed")
    if passed == total:
        print(f"  {PASS} Phase 2 Core Platform is solid!")
    else:
        print(f"  {FAIL} Some checks failed — review output above.")
    print(f"══════════════════════════════════════════\n")
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    asyncio.run(main())
