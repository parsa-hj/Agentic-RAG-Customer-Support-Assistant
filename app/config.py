import os
from dataclasses import dataclass

try:
    # Prefer loading a local .env file when present for development convenience.
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    # If python-dotenv is not installed, fall back to environment variables.
    pass


@dataclass(frozen=True)
class Settings:
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3")
    max_memory_messages: int = int(os.getenv("MAX_MEMORY_MESSAGES", "5"))


settings = Settings()
