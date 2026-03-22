# Ref: agent-workspace-platform-doc.docx - Seção 2 (Stack Técnica)
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    APP_NAME: str = "Monolith"
    VERSION: str = "1.0.42-stable"
    DEBUG: bool = True
    
    VAULT_PATH: Path = Path("vault")
    DB_FILE: str = "workspace.db"
    AGNO_DB_FILE: str = "agno.db"
    LANCEDB_URI: str = "lancedb_data"
    
    GROQ_API_KEY: str = ""
    GOOGLE_API_KEY: str = ""
    TAVILY_API_KEY: str = ""
    
    AGENT_ROOTS: str = ""  # semicolon-separated paths
    
    HOST: str = "0.0.0.0"
    PORT: int = 8080
    
    # Auth
    JWT_SECRET: str = "change-me-to-a-random-secret-at-least-32-chars"
    JWT_EXPIRY_DAYS: int = 7

    # LLM pricing (USD per 1k tokens) — Ref: fase5-modulos-negocio-configuracoes.docx Prompt 2
    GROQ_PRICE_PER_1K_INPUT: float = 0.00002
    GROQ_PRICE_PER_1K_OUTPUT: float = 0.00002
    GEMINI_PRICE_PER_1K: float = 0.000015
    
    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}
    
    @property
    def agent_root_paths(self) -> list[Path]:
        if not self.AGENT_ROOTS:
            return []
        return [Path(p.strip()) for p in self.AGENT_ROOTS.split(";") if p.strip()]

settings = Settings()

