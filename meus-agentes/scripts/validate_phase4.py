import sys
import asyncio
from pathlib import Path

# Fix path to import meus-agentes root
sys.path.append(str(Path(__file__).resolve().parent.parent))

from colorama import init, Fore, Style

from config.settings import settings
from api.services.db import get_workspace_db, init_workspace_db
from api.services.knowledge_service import knowledge_service
from api.integrations.alert_engine import alert_engine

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


async def check_knowledge():
    print(f"\n{Fore.CYAN}1. Base de Conhecimento (Knowledge Engine){Style.RESET_ALL}")
    try:
        # Mock file for test
        test_file = settings.VAULT_PATH / "test_note.md"
        test_file.write_text("Hello [[World]]", encoding="utf-8")
        
        # Test Graph
        graph = knowledge_service.get_graph()
        check(isinstance(graph.get("nodes"), list), "get_graph retornou listagem de nodos")
        
        # Test save note
        success = knowledge_service.save_note(str(test_file), "Hello [[World]] updated")
        check(success, "save_note salvou arquivo md corretamente")
        
        # Cleanup
        if test_file.exists():
             test_file.unlink()
    except Exception as e:
         print(f"  {Fore.RED}Erro no bloco knowledge: {e}{Style.RESET_ALL}")


async def check_integrations():
    print(f"\n{Fore.CYAN}2. Integrations Factory & Alerts{Style.RESET_ALL}")
    db = await get_workspace_db()
    try:
        # 1. Insert fake logs to trigger rule
        from datetime import datetime
        now = datetime.now().isoformat()
        
        for _ in range(3):
            await db.execute(
                "INSERT INTO integration_logs (agent, integration, action, latency_ms, status_code, error, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                ("TestAgent", "test_api", "ping", 150, 500, "Internal Error", now)
            )
        await db.commit()
        
        # 2. Trigger check rules manually
        await alert_engine._check_rules()
        
        # 3. Check if alert was generated
        cursor = await db.execute("SELECT * FROM integration_alerts WHERE integration = 'test_api' AND rule_name = 'consecutive_errors'")
        row = await cursor.fetchone()
        
        check(row is not None, "AlertEngine detectou 3 falhas consecutivas e disparou alerta")
        
        # Cleanup
        await db.execute("DELETE FROM integration_logs WHERE integration = 'test_api'")
        await db.execute("DELETE FROM integration_alerts WHERE integration = 'test_api'")
        await db.commit()
        
    except Exception as e:
         print(f"  {Fore.RED}Erro no bloco integrations: {e}{Style.RESET_ALL}")
    finally:
         await db.close()

         
async def check_factories():
    print(f"\n{Fore.CYAN}3. Agent & Skills Factories{Style.RESET_ALL}")
    try:
        from api.services.skills_service import skills_service
        library = skills_service.get_library()
        check(len(library) > 0, "Lista de Skills da biblioteca está populada")
        
        lib_data = skills_service.list_skills()
        check("skills" in lib_data and "tools" in lib_data, "Listagem local de tools/skills retorna JSON estruturado")
        
        # Test Agent builder instantion
        from agents.agent_builder_agent import agent_builder_agent
        check(agent_builder_agent.name == "AgentBuilder", "O meta-agente AgentBuilder foi instanciado corretamente")
    except Exception as e:
         print(f"  {Fore.RED}Erro no bloco factories: {e}{Style.RESET_ALL}")

                
async def main():
    print(f"{Fore.MAGENTA}══════════════════════════════════════════{Style.RESET_ALL}")
    print(f"{Fore.MAGENTA}  Agent Workspace Platform — Phase 4 Check{Style.RESET_ALL}")
    print(f"{Fore.MAGENTA}══════════════════════════════════════════{Style.RESET_ALL}")

    await init_workspace_db()

    await check_knowledge()
    await check_integrations()
    await check_factories()

    print(f"\n{Fore.MAGENTA}══════════════════════════════════════════{Style.RESET_ALL}")
    if passed_checks == total_checks:
        print(f"  Result: {passed_checks}/{total_checks} checks passed")
        print(f"  {Fore.GREEN}✅ Phase 4 Knowledge & Factories is solid!{Style.RESET_ALL}")
        sys.exit(0)
    else:
        print(f"  Result: {passed_checks}/{total_checks} checks passed")
        print(f"  {Fore.RED}❌ Some checks failed — review output above.{Style.RESET_ALL}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
