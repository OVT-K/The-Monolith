---
skill: agno
versao: 1.0
modulo: core
agentes_que_usam: [todos]
requer_disclaimer: false
---

# Agno Framework

## Para que serve esta skill
Define os padroes obrigatorios do Agno Framework para criacao de agentes na plataforma.

## Padroes obrigatorios
- Use `agno.agent.Agent` com factory pattern `create_{name}_agent() -> Agent`
- Sempre definir Groq primario + Gemini fallback
- Importar modelos de `core.models`: `GROQ_PRIMARY`, `GEMINI_FALLBACK`
- Importar skills de `core.skills`: `load_skill()`
- `markdown=True` sempre presente
- `show_tool_calls=False` em producao
- Nome do agente em PascalCase com sufixo Agent

## Como aplicar
```python
from core.models import GROQ_PRIMARY, GEMINI_FALLBACK
from core.skills import load_skill

def create_example_agent() -> Agent:
    return Agent(
        name="ExampleAgent",
        model=Groq(id=GROQ_PRIMARY),
        fallback_model=Gemini(id=GEMINI_FALLBACK),
        instructions=load_skill("example") + EXAMPLE_INSTRUCTIONS,
        markdown=True,
        show_tool_calls=False,
    )
```

## Red flags
- Modelo hardcoded sem usar core.models
- Agente sem fallback_model
- _load_skill() copiada localmente
