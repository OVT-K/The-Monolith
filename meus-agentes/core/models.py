"""Nomes de modelos centralizados. Atualizar aqui reflete em todo o projeto."""

# PRIMARIO — usar em todos os agentes
GROQ_PRIMARY = "llama-3.3-70b-versatile"

# FALLBACK — obrigatorio em todos os agentes
GEMINI_FALLBACK = "gemini-2.0-flash"

# ESPECIALIZADOS — usar apenas quando o primario nao atende
GROQ_FAST = "llama-3.1-8b-instant"
GROQ_VISION = "llama-3.2-90b-vision-preview"
