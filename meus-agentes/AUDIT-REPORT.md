# Audit Report — Agent Workspace Platform

Data: 2026-03-22

## Resumo executivo

- Agentes auditados: 123
- Tools auditadas: 0 implementações (7 módulos com `__init__.py` vazio)
- Violações críticas: 18
- Violações altas: 12
- Módulos incompletos: 8 (todos — faltam abas/funcionalidades documentadas)
- Skills no vault: 4 (esperadas: 76)
- Total de itens encontrados: 47

---

## Violações CRÍTICAS

| # | Arquivo | Problema | Impacto |
|---|---------|----------|---------|
| C1 | `core/` (inexistente) | Diretório `core/` com `models.py`, `skills.py`, `vault.py` **não existe** | 123 agentes não podem importar de `core.models`/`core.skills` conforme CODE-STANDARDS |
| C2 | Todos os 123 agentes | Modelo LLM hardcoded (`"llama-3.3-70b-versatile"`) em vez de importar de `core.models` | Se Groq deprecar modelo, precisa atualizar 123 arquivos |
| C3 | Todos os 123 agentes | Nenhum usa `core.skills.load_skill()` — instructions são strings inline | Skills do vault ignoradas, agentes sem contexto especializado |
| C4 | 10 agentes root | Sem `fallback_model=Gemini(...)` — falha total se Groq cair | `qa_agent.py`, `research_agent.py`, `doc_agent.py`, `task_agent.py`, `learning_agent.py`, `roadmap_agent.py`, `agent_builder_agent.py`, `instagram_agent.py`, `tiktok_agent.py`, `x_agent.py` |
| C5 | 7 dirs em `tools/` | **Zero implementações de tools** — apenas `__init__.py` vazio | 123 agentes não têm ferramentas para executar ações (market_data, vault, DB, etc.) |
| C6 | `vault/_config/skills/` | Apenas 4 skills genéricas (`agno.md`, `fastapi.md`, `python.md`, `obsidian.md`) — esperadas 76 | Agentes não têm instruções especializadas por domínio |
| C7 | 4 skills existentes | Nenhuma tem frontmatter YAML obrigatório (`skill`, `versao`, `modulo`) | Busca semântica e indexação comprometidas |
| C8 | Skills financeiras/saúde | Nenhum disclaimer obrigatório presente | Trading, Personal (saúde/finanças) violam requisito de compliance |
| C9 | `agent_factory.py` | Não segue padrão `AGENTS_{MODULO}` separados — usa registry dinâmico com `discover_agents()` | Impossível saber quais agentes estão registrados sem executar o código |
| C10 | 3 agentes marketing | Usam assignment direto (`agent = Agent(...)`) em vez de factory function | `instagram_agent.py`, `tiktok_agent.py`, `x_agent.py` — não registráveis |

---

## Violações ALTAS

| # | Arquivo | Problema | Impacto |
|---|---------|----------|---------|
| A1 | Todos os 123 agentes | `show_tool_calls=False` ausente | Tool calls visíveis no chat em produção |
| A2 | Todos os 123 agentes | Nome usa Title Case com espaços (`"Market Data Agent"`) em vez de PascalCase (`"MarketDataAgent"`) | Inconsistência de nomenclatura vs CODE-STANDARDS |
| A3 | Todos os 123 agentes | `CONSTANTE_INSTRUCTIONS` não definida fora da factory — instructions inline | Dificulta reutilização e manutenção |
| A4 | Todos os 123 agentes | Passam `api_key=settings.GROQ_API_KEY` explicitamente no construtor | Agno usa env vars automaticamente — redundante e viola encapsulamento |
| A5 | ~14 routers | Sem `request.state.user_id` — endpoints sem isolamento por usuário | `knowledge.py`, `financial.py`, `marketing.py`, `meeting.py`, `brainstorm.py`, `integrations.py`, `projects.py`, `settings.py`, `workflows.py` |
| A6 | `api/workflows/scheduler.py` | Sem timezone em CronTrigger — não usa `America/Sao_Paulo` | Jobs podem executar em horário errado |
| A7 | `api/workflows/scheduler.py` | Sem `register_{modulo}_schedules()` por módulo | Apenas 1 job genérico, esperados 26 jobs documentados |
| A8 | `api/workflows/scheduler.py` | Sem `max_instances=1` nos jobs | Mesmo job pode rodar em paralelo |
| A9 | `roadmap_agent.py` | `show_tool_calls=True` explícito (deveria ser False) | Tool calls visíveis para usuário |
| A10 | Sidebar (`sidebar.html`) | Apenas módulos Core listados — falta TikTok, News, Tech, Council, Trading, Revenue, Personal | 7 módulos de negócio inacessíveis na navegação |
| A11 | Templates | Faltam templates para: TikTok Studio, News Intelligence, Tech Research, The Council, Trading Intelligence, Revenue Intelligence, Vida Pessoal | 7 módulos sem interface visual |
| A12 | `agent_factory.py` | `settings.GEMINI_API_KEY` referenciada nos agentes mas não existe em `config/settings.py` | Possível AttributeError em runtime ao instanciar agentes com fallback |

---

## Módulos incompletos (por aba faltando)

| Módulo | Abas Esperadas | Abas Presentes | O que falta |
|--------|---------------|----------------|-------------|
| Plataforma Core | 7 (Dashboard, Chat, Kanban, Agentes, Workflows, Alertas, Conhecimento) | 5 parciais | Tab Alertas, tab Agentes (registry completo), SSE em Dashboard |
| TikTok Studio | 4 (Overview, Tendências, Roteiros, Performance) | 0 | Módulo inteiro: template, router dedicado, 11 agentes sem tools |
| News Intelligence | 4 (Feed ao Vivo, Fact-Check, Distribuição, Calendário Macro) | 0 | Módulo inteiro: template, router, SSE, 10 agentes sem tools |
| Tech Research | 4 (Radar, GitHub Scout, Skills Geradas, Testes) | 0 | Módulo inteiro: template, router, 10 agentes sem tools |
| The Council | 4 (Organograma, Sessões, Decisões, Reviews) | 0 | Módulo inteiro: template, router, 1 agente sem tools |
| Trading Intelligence | 6 (Dashboard, Previsões, Carteira, Macro, Alertas, Accuracy) | 0 | Módulo inteiro: template, router, 10 agentes sem tools |
| Revenue Intelligence | 5 (Dashboard, Modelos, Agentes, Workflows, Compliance) | 0 | Módulo inteiro: template, router, 27 agentes sem tools |
| Vida Pessoal | 8 (Hoje, Finanças, Hábitos, Saúde, Mente, Lazer, Carreira, Documentos) | 0 | Módulo inteiro: template, router, 51 agentes sem tools |

---

## Sugestões de melhoria

| Área | Sugestão | Impacto | Esforço |
|------|----------|---------|---------|
| Performance | Cache LRU em `load_skill()` (já no CODE-STANDARDS, não implementado) | Alto | 1h |
| Performance | Lazy loading de agentes no `agent_factory.py` | Médio | 2h |
| UX | Loading states nos botões HTMX (htmx-indicator) | Alto | 2h |
| UX | Toast notifications para ações de agentes | Médio | 3h |
| Confiabilidade | Retry com backoff em chamadas httpx nas tools | Alto | 4h |
| Confiabilidade | Health check por agente (não só /health geral) | Médio | 2h |
| Observabilidade | Logging estruturado com módulo/agente/tool em cada log | Alto | 4h |
| Observabilidade | Métricas de uso por agente (calls, latência, erros) | Alto | 6h |
| Segurança | Rate limiting por endpoint com slowapi | Alto | 3h |
| Segurança | Validar JWT_SECRET não é o valor default em produção | Alto | 1h |

---

## Análise por severidade

### Distribuição
- **CRÍTICO**: 10 itens — bloqueiam funcionamento ou violam segurança
- **ALTO**: 12 itens — funcionalidade degradada ou inconsistência séria
- **MÉDIO**: 15 itens — convenções não seguidas, melhorias de UX
- **BAIXO**: 10 itens — sugestões de otimização e boas práticas

### Módulos com mais problemas (prioridade de correção)
1. **core/** — Inexistente (impacta TODOS os 123 agentes)
2. **tools/** — Zero implementações (impacta TODOS os agentes)
3. **vault/_config/skills/** — 4/76 skills (impacta instruções de todos os agentes)
4. **agent_factory.py** — Não segue padrão modular
5. **Agentes root** (10) — Sem fallback, patterns legados
