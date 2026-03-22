---
skill: obsidian
versao: 1.0
modulo: core
agentes_que_usam: [QAAgent, ResearchAgent, DocAgent, TaskAgent, LearningAgent]
requer_disclaimer: false
---

# Obsidian Integration

## Para que serve esta skill
Define os padroes de integracao com o vault Obsidian como segundo cerebro.

## Padroes obrigatorios
- Arquivos em kebab-case com data: `YYYY-MM-DD.md`
- Frontmatter YAML obrigatorio em todos os arquivos
- Tags como listas planas: `tags: [tag1, tag2]`
- Links internos com `[[nome-da-nota]]`
- Paths via `Path(os.getenv("VAULT_PATH", "./vault"))`

## Formato de frontmatter
```yaml
---
modulo: nome_do_modulo
tipo: tipo_do_conteudo
data: YYYY-MM-DD
agente: NomeDoAgente
versao: 1
---
```

## Red flags
- Arquivos sem frontmatter
- Paths hardcoded sem usar VAULT_PATH
- Escrita sem encoding UTF-8
