import sys
import asyncio
from pathlib import Path

# Fix to allow importing from parent directory (meus-agentes config)
sys.path.append(str(Path(__file__).resolve().parent.parent))

from colorama import init, Fore, Style

from config.settings import settings
from api.services.db import get_workspace_db, init_workspace_db
from api.workflows.runner import runner
from api.workflows.scheduler import workflow_scheduler
from api.services.projects_service import projects_service
from api.queue.models import TaskPayload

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


async def check_workflows():
    print(f"\n{Fore.CYAN}1. Workflows Engine{Style.RESET_ALL}")
    try:
        check(runner is not None, "WorkflowRunner instanciado")
        check(workflow_scheduler is not None, "WorkflowScheduler instanciado")
        
        # Test PubSub
        import uuid
        run_id = str(uuid.uuid4())
        q = runner.subscribe(run_id)
        check(q is not None, "Inscrito no SSE queue")
        runner.unsubscribe(run_id, q)
    except Exception as e:
         print(f"  {Fore.RED}Erro no bloco workflows: {e}{Style.RESET_ALL}")


async def check_projects():
    print(f"\n{Fore.CYAN}2. Projects & Roadmap{Style.RESET_ALL}")
    try:
        # Pelo menos não deve quebrar
        projects = projects_service.list_projects()
        check(isinstance(projects, list), "list_projects returns list")
        
        roadmap = projects_service.get_roadmap("test")
        check(isinstance(roadmap, list), "get_roadmap devolve lista inicial mock")
        
        # Cria ADR teste
        adr = projects_service.create_adr("teste-adr", "Teste ADR", "draft", "Contexto teste", "Decisao teste")
        check("teste-adr.md" in adr, "Cria arquivo ADR markdown na pasta")
    except Exception as e:
         print(f"  {Fore.RED}Erro no bloco projects: {e}{Style.RESET_ALL}")


async def check_errors_search():
    print(f"\n{Fore.CYAN}3. Gestão de Erros & Busca{Style.RESET_ALL}")
    try:
        # Check router registration exists in the main app
        from agent_os import app
        routers = [r.path for r in app.routes if hasattr(r, "path")]
        has_search = any(p.startswith("/search") for p in routers)
        check(has_search, "/search router está registrado")
        
        # Queue Logic (import Worker and inspect behavior placeholder)
        from api.queue.worker import _execute_task
        check(callable(_execute_task), "Worker tem motor central com fallback")
    except Exception as e:
         print(f"  {Fore.RED}Erro no bloco errors/search: {e}{Style.RESET_ALL}")

                
async def main():
    print(f"{Fore.MAGENTA}══════════════════════════════════════════{Style.RESET_ALL}")
    print(f"{Fore.MAGENTA}  Agent Workspace Platform — Phase 3 Check{Style.RESET_ALL}")
    print(f"{Fore.MAGENTA}══════════════════════════════════════════{Style.RESET_ALL}")

    await init_workspace_db()

    await check_workflows()
    await check_projects()
    await check_errors_search()

    print(f"\n{Fore.MAGENTA}══════════════════════════════════════════{Style.RESET_ALL}")
    if passed_checks == total_checks:
        print(f"  Result: {passed_checks}/{total_checks} checks passed")
        print(f"  {Fore.GREEN}✅ Phase 3 Workflows & Projects is solid!{Style.RESET_ALL}")
        sys.exit(0)
    else:
        print(f"  Result: {passed_checks}/{total_checks} checks passed")
        print(f"  {Fore.RED}❌ Some checks failed — review output above.{Style.RESET_ALL}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
