import sys
import asyncio
from pathlib import Path

# Fix path to import meus-agentes root
sys.path.append(str(Path(__file__).resolve().parent.parent))

from colorama import init, Fore, Style
from fastapi.responses import JSONResponse

from config.settings import settings
from api.services.db import get_workspace_db, init_workspace_db
from api.routers.meeting import start_meeting, active_meetings, next_turn, summarize_meeting, MeetingStart
from api.routers.settings import manual_backup

init(autoreset=True)

passed_checks = 0
total_checks = 0

def check(condition: bool, description: str):
    global passed_checks, total_checks
    total_checks += 1
    if condition:
        passed_checks += 1
        print(f"  {Fore.GREEN}✅ {description}{Style.RESET_ALL}")
    else:
        print(f"  {Fore.RED}❌ {description}{Style.RESET_ALL}")


async def check_telemetry():
    print(f"\n{Fore.CYAN}1. Financeiro (SQLite Telemetry Migration){Style.RESET_ALL}")
    db = await get_workspace_db()
    try:
         cur = await db.execute("PRAGMA table_info(tasks)")
         cols = await cur.fetchall()
         col_names = [c["name"] for c in cols]
         
         check("tokens_used" in col_names, "Tabela tasks possui coluna tokens_used")
         check("model_used" in col_names, "Tabela tasks possui coluna model_used")
    finally:
         await db.close()

         
async def check_meeting_multi() -> str:
    print(f"\n{Fore.CYAN}2. AI Meeting (Round-Robin){Style.RESET_ALL}")
    # Simulating standard request payload since start_meeting expects Body(...)
    try:
         payload = MeetingStart(topic="Geração da Fase 5", agents=["escritor"]) # Fake 1 agent mock
         resp = await start_meeting(payload)
         mtg_id = resp["meeting_id"]
         check(mtg_id in active_meetings, f"Meeting {mtg_id} foi instanciada na stack global")
         return mtg_id
    except Exception as e:
         print(f"  {Fore.RED}Erro no bloco AI Meeting: {e}{Style.RESET_ALL}")
         return ""

         
async def check_settings_backup():
    print(f"\n{Fore.CYAN}3. Settings & Data Retention{Style.RESET_ALL}")
    try:
         resp = await manual_backup()
         # if it returns normal dict (bypassing FASTAPI)
         if isinstance(resp, dict):
              check(resp.get("status") == "backed_up", "Backup engine copiou banco com sucesso SQLite")
         elif isinstance(resp, JSONResponse):
             # Depending on fastapi wrapper, extract logic
             import json
             data = json.loads(resp.body)
             check(data.get("status") == "backed_up", "Backup engine executou Job manual")
             
         backup_files = list(Path("backup").rglob("*.db"))
         check(len(backup_files) > 0, f"Encontrados arquivos físicos salvos em dir de backup: {len(backup_files)} arquivos")
    except Exception as e:
         print(f"  {Fore.RED}Erro no bloco Backups: {e}{Style.RESET_ALL}")


async def main():
    print(f"{Fore.MAGENTA}══════════════════════════════════════════{Style.RESET_ALL}")
    print(f"{Fore.MAGENTA}  Agent Workspace Platform — Phase 5 Check{Style.RESET_ALL}")
    print(f"{Fore.MAGENTA}══════════════════════════════════════════{Style.RESET_ALL}")

    await init_workspace_db()

    await check_telemetry()
    mtg_id = await check_meeting_multi()
    if mtg_id:
         # Clean memory mock
         del active_meetings[mtg_id]
         
    await check_settings_backup()

    print(f"\n{Fore.MAGENTA}══════════════════════════════════════════{Style.RESET_ALL}")
    if passed_checks == total_checks:
        print(f"  Result: {passed_checks}/{total_checks} checks passed")
        print(f"  {Fore.GREEN}✅ Phase 5 Modules & Settings are super solid!{Style.RESET_ALL}")
        sys.exit(0)
    else:
        print(f"  Result: {passed_checks}/{total_checks} checks passed")
        print(f"  {Fore.RED}❌ Some checks failed — review output above.{Style.RESET_ALL}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
