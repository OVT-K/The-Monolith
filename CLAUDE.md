# Agent Workspace Platform — Guia para Claude Code

## Comando para rodar o projeto
uv run uvicorn agent_os:app --reload --port 8000

## Comando para testar uma tool
uv run python -c "from tools.{modulo}.{nome}_tool import {Nome}Tool; t = {Nome}Tool(); print(t.metodo('teste'))"

## Stack
- Python 3.12, Agno Framework, FastAPI, HTMX, SSE, SQLite, LanceDB
- uv para dependências (não pip, não poetry)
- Groq primário (llama-3.3-70b-versatile) + Gemini fallback (gemini-2.0-flash)

## Regras absolutas (não negociáveis)
1. Ler CODE-STANDARDS-boas-praticas.docx antes de criar qualquer componente
2. Tools SEMPRE retornam str — nunca dict, list, None ou exception
3. Agentes SEMPRE têm fallback_model=Gemini(id=GEMINI_FALLBACK)
4. Importar de core.skills, core.models, core.vault — nunca copiar helpers
5. SQL SEMPRE parametrizado com (?) — zero f-strings em SQL
6. Vault SEMPRE com encoding='utf-8' e mkdir(parents=True, exist_ok=True)

## Onde encontrar cada coisa
- Padrões de código:    CODE-STANDARDS-boas-praticas.docx
- Spec de módulos:      COMPILADO-GERAL-novos-modulos.docx
- Spec detalhada:       {modulo}-tecnico-completo.docx
- Telas de referência:  TODAS-AS-TELAS-agent-workspace.html
- Skills existentes:    vault/_config/skills/

## Estrutura de módulo novo
agents/{modulo}/__init__.py
agents/{modulo}/{nome}_agent.py
tools/{modulo}/__init__.py
tools/{modulo}/{nome}_tool.py
api/routers/{modulo}.py
api/services/{modulo}_service.py
vault/{modulo}/config/