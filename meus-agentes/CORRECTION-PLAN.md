# Correction Plan — Agent Workspace Platform

Data: 2026-03-22
Baseado em: AUDIT-REPORT.md

---

## BLOCO A — CORREÇÕES CRÍTICAS

### A1. Criar módulo `core/` (models.py, skills.py, vault.py)

**Problema**: `core/` não existe. Todos os 123 agentes hardcodam strings de modelo e não usam `load_skill()`.

**Correção**:
1. Criar `core/__init__.py`
2. Criar `core/models.py` com constantes `GROQ_PRIMARY`, `GEMINI_FALLBACK`, `GROQ_FAST`
3. Criar `core/skills.py` com `load_skill()` + cache LRU
4. Criar `core/vault.py` com `vault_read()`, `vault_write()`, `vault_append_today()`

**Impacto**: Desbloqueia padronização de todos os agentes.

---

### A2. Corrigir 10 agentes root sem fallback_model

**Problema**: `qa_agent.py`, `research_agent.py`, `doc_agent.py`, `task_agent.py`, `learning_agent.py`, `roadmap_agent.py`, `agent_builder_agent.py`, `instagram_agent.py`, `tiktok_agent.py`, `x_agent.py` — sem fallback.

**Correção**: Adicionar `fallback_model=Gemini(id=GEMINI_FALLBACK)` + importar de `core.models`.

---

### A3. Corrigir 3 agentes marketing sem factory function

**Problema**: `instagram_agent.py`, `tiktok_agent.py`, `x_agent.py` usam `agent = Agent(...)` direto.

**Correção**: Converter para `create_{nome}_agent() -> Agent` pattern.

---

### A4. Adicionar `show_tool_calls=False` em todos os agentes

**Problema**: 123 agentes sem `show_tool_calls=False`.

**Correção**: Script de batch update ou correção manual nos agentes que serão tocados.

---

### A5. Corrigir `GEMINI_API_KEY` → `GOOGLE_API_KEY` nos agentes

**Problema**: Agentes referenciam `settings.GEMINI_API_KEY` mas settings tem `GOOGLE_API_KEY`.

**Correção**: Ao migrar para `core.models`, as api_keys serão resolvidas por env var (Agno auto-detecta).

---

### A6. Frontmatter YAML nas 4 skills existentes

**Problema**: Skills sem frontmatter — busca semântica comprometida.

**Correção**: Adicionar `---\nskill: nome\nversao: 1.0\nmodulo: core\n---` em cada skill.

---

## BLOCO B — MÓDULOS INCOMPLETOS

> **Nota**: Implementar todos os 8 módulos completos com todas as abas é um esforço massivo (188 agentes, 54 tools, 76 skills, 8 templates, 8 routers, 8 services). O Bloco B foca em criar a **estrutura funcional mínima** para cada módulo.

### B1. Criar templates para os 7 módulos de negócio faltantes

Módulos: TikTok Studio, News Intelligence, Tech Research, The Council, Trading Intelligence, Revenue Intelligence, Vida Pessoal.

Para cada: criar `workspace/templates/modules/{modulo}.html` com as abas corretas.

---

### B2. Criar routers dedicados para módulos de negócio

Routers faltantes: `api/routers/tiktok.py`, `api/routers/news.py`, `api/routers/techresearch.py`, `api/routers/council.py`, `api/routers/trading.py`, `api/routers/revenue.py`, `api/routers/personal.py`.

---

### B3. Atualizar sidebar com todos os 8 módulos

Adicionar links para os 7 módulos de negócio na sidebar com ícones apropriados.

---

### B4. Registrar novos routers no agent_os.py

Incluir os 7 novos routers com `app.include_router()`.

---

## BLOCO C — MELHORIAS E SUGESTÕES

(A implementar após Blocos A e B estarem completos)

1. Implementar tools reais para cada módulo
2. Criar as 72 skills faltantes com frontmatter
3. Implementar scheduler com 26 jobs documentados
4. Refatorar agent_factory.py para padrão AGENTS_{MODULO}
5. Adicionar rate limiting e validação de JWT_SECRET
6. Implementar SSE em módulos que requerem (Trading, Council, News, Core)
7. Adicionar loading states e toast notifications no frontend

---

## Ordem de execução

1. **A1** → Criar `core/` (desbloqueia tudo)
2. **A2-A5** → Corrigir agentes root (10 agentes)
3. **A6** → Frontmatter nas skills
4. **B1-B4** → Estrutura dos módulos de negócio
5. **Bloco C** → Melhorias incrementais
