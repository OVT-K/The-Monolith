---
skill: fastapi
versao: 1.0
modulo: core
agentes_que_usam: [DocAgent, AgentBuilderAgent]
requer_disclaimer: false
---

# FastAPI Standards

## Para que serve esta skill
Define os padroes de routers, endpoints e SSE da plataforma FastAPI.

## Padroes obrigatorios
- Um router por modulo em `api/routers/{modulo}.py`
- Mount com `include_router()` em `agent_os.py`
- Use lifespan para setup/teardown
- Auth com `Depends(get_current_user)` em todos os endpoints
- Schemas Pydantic para request/response (nunca `payload: dict`)
- SSE com `event: {type}\ndata: {json}\n\n`

## Como aplicar
```python
router = APIRouter(prefix="/modulo", tags=["modulo"])

@router.get("/endpoint")
async def endpoint(user: User = Depends(get_current_user)):
    ...
```

## Red flags
- Endpoints sem auth
- Payload como dict sem validacao
- SSE sem event type
