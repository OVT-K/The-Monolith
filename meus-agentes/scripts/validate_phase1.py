"""validate_phase1.py — Verifies Phase 1 (Foundation) is correctly implemented.

Run with: uv run scripts/validate_phase1.py
"""
# Ref: fase1-doc-tecnico-prompts-cursor.docx - Prompt 6 (Validação)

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
    print("  Agent Workspace Platform — Phase 1 Check")
    print("══════════════════════════════════════════\n")

    # ── 1. Database ────────────────────────────────────────────────────────────
    print("1. Database (workspace.db)")
    try:
        from api.services.db import init_workspace_db, get_workspace_db
        await init_workspace_db()
        db = await get_workspace_db()
        try:
            cursor = await db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            )
            tables = {row[0] for row in await cursor.fetchall()}
        finally:
            await db.close()

        required = {"users", "sessions", "tasks", "workflows", "workflow_runs",
                    "notifications", "integrations", "chat_sessions", "chat_messages"}
        missing = required - tables
        check("All required tables exist", not missing,
              f"missing: {missing}" if missing else f"{len(required)} tables OK")
    except Exception as exc:
        check("Database init", False, str(exc))

    # ── 2. Auth ────────────────────────────────────────────────────────────────
    print("\n2. Auth (JWT + users)")
    try:
        from api.auth.service import create_token, verify_token, ensure_default_admin
        await ensure_default_admin()

        token = create_token("test-id", "test-user", "member")
        check("create_token produces non-empty string", bool(token))

        payload = verify_token(token)
        check("verify_token decodes correctly",
              payload is not None and payload.get("username") == "test-user")

        bad = verify_token("not.a.real.token")
        check("verify_token rejects invalid token", bad is None)

    except Exception as exc:
        check("Auth module", False, str(exc))

    # ── 3. Async Queue ────────────────────────────────────────────────────────
    print("\n3. Async Queue")
    try:
        from api.queue.queue import TaskQueue
        from api.queue.models import TaskPayload
        from api.queue.retry import should_retry, backoff_seconds

        q = TaskQueue()
        check("TaskQueue instantiates", True)

        p = TaskPayload(id="t1", user_id="u1", agent="qa", message="hello", retry_count=0)
        check("TaskPayload instantiates", True)

        check("should_retry returns True when retries remain", should_retry(p))
        check("backoff_seconds returns 5 for first retry", backoff_seconds(0) == 5)
        check("backoff_seconds returns 30 for second retry", backoff_seconds(1) == 30)
        check("backoff_seconds returns 120 for third retry", backoff_seconds(2) == 120)

    except Exception as exc:
        check("Async queue", False, str(exc))

    # ── 4. Vault Watcher ──────────────────────────────────────────────────────
    print("\n4. Vault Watcher + Indexer")
    try:
        from api.vault.watcher import VaultWatcher
        from api.vault.indexer import VaultIndexer
        from api.vault.sync_service import SyncService

        w = VaultWatcher("vault")
        check("VaultWatcher instantiates", True)

        idx = VaultIndexer()
        check("VaultIndexer instantiates", True)

        ss = SyncService()
        check("SyncService instantiates", True)

    except Exception as exc:
        check("Vault watcher", False, str(exc))

    # ── Summary ──────────────────────────────────────────────────────────────
    passed = sum(results)
    total = len(results)
    print(f"\n══════════════════════════════════════════")
    print(f"  Result: {passed}/{total} checks passed")
    if passed == total:
        print(f"  {PASS} Phase 1 Foundation is solid!")
    else:
        print(f"  {FAIL} Some checks failed — review output above.")
    print(f"══════════════════════════════════════════\n")
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    asyncio.run(main())
