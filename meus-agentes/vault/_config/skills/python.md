---
skill: python
versao: 1.0
modulo: core
agentes_que_usam: [todos]
requer_disclaimer: false
---

# Python Standards

## Para que serve esta skill
Define os padroes Python obrigatorios para todo o codigo da plataforma.

## Padroes obrigatorios
- Type hints em todas as funcoes e metodos
- Pydantic v2 para validacao de dados
- Async first para operacoes I/O
- Encoding UTF-8 explicito em toda leitura/escrita de arquivo
- `mkdir(parents=True, exist_ok=True)` antes de escrever em diretorio
- SQL sempre parametrizado com `(?)` — zero f-strings em SQL
- httpx com `timeout=10.0` em todas as chamadas HTTP

## Como aplicar
```python
def process(data: str) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return "resultado"
```

## Red flags
- Funcoes sem type hints
- `open(f, 'w')` sem encoding
- f-strings em queries SQL
- httpx sem timeout
