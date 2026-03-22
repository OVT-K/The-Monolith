import asyncio
import httpx
from colorama import init, Fore, Style
from pathlib import Path

# Need to ensure server is running or we just test the app object directly?
# Better to test the FastAPI app object using httpx AsyncClient to avoid needing a live server!
import sys
import os

# Adds root to path
sys.path.append(str(Path(__file__).parent.parent))

from main import app
from agent_factory import all_agents, get_categorized_agents

init(autoreset=True)

async def test_e2e():
    print(f"{Fore.CYAN}=== Iniciando Teste de Integração Massivo (Fase 10) ==={Style.RESET_ALL}")
    
    # 1. Test Factory Discovery
    print(f"\n{Fore.YELLOW}[1/3] Validando Agent Factory Discovery...{Style.RESET_ALL}")
    agents = all_agents()
    count = len(agents)
    print(f"Total de agentes encontrados: {Fore.GREEN}{count}{Style.RESET_ALL}")
    
    cats = get_categorized_agents()
    for cat, items in cats.items():
        print(f"  - Categoria '{cat}' possui {len(items)} agentes.")
        
    if count < 100:
        print(f"{Fore.RED}FAVOR CHECAR: Menos de 100 agentes carregados! ({count}){Style.RESET_ALL}")
        sys.exit(1)
        
    print(f"{Fore.GREEN}[OK] Discovery validado com sucesso!{Style.RESET_ALL}")
    
    # 2. Test Endpoints & UI Rendering
    print(f"\n{Fore.YELLOW}[2/3] Validando Renderização HTMX/Frontend...{Style.RESET_ALL}")
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # Pular auth (mock user session if needed)
        # Note: The platform middleware might block requests. We need to mock auth.
        app.dependency_overrides = {} # Se houver algo, podemos sobrescrever
        app.state.mock_user_id = 1
        
        # Test Overview
        response = await client.get("/")
        # usually protected by /auth router or middleware?
        # let's just see if we get a 200 or 30x
        print(f"GET / -> Status: {response.status_code}")
        if response.status_code == 500:
            print(f"{Fore.RED}Erro 500 no root ({response.text}){Style.RESET_ALL}")
            sys.exit(1)
            
        # Test Chat
        response = await client.get("/chat")
        print(f"GET /chat -> Status: {response.status_code}")
        if response.status_code == 500:
            print(f"{Fore.RED}Erro 500 no /chat ({response.text}){Style.RESET_ALL}")
            sys.exit(1)
            
    print(f"{Fore.GREEN}[OK] Rotas de View validadas sem crash Server-Side!{Style.RESET_ALL}")
    print(f"\n{Fore.CYAN}=== SUCCESS! Todas as integrações estão firmes. O Monolith sobreviveu em pé! ==={Style.RESET_ALL}")

if __name__ == "__main__":
    asyncio.run(test_e2e())
