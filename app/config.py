"""
Central configuration module.

Loads environment variables once and exposes a single Settings object
that the rest of the application imports. Keeping configuration in one
place avoids scattering `os.getenv` calls across the codebase.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings:
    """Application-wide settings, populated from environment variables."""

    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    GROQ_API_URL: str = "https://api.groq.com/openai/v1/chat/completions"

    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.4"))
    LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "2048"))
    LLM_MAX_RETRIES: int = int(os.getenv("LLM_MAX_RETRIES", "1"))

    APP_NAME: str = "Autonomous AI Agent"
    APP_VERSION: str = "1.0.0"

    MIN_REQUEST_LENGTH: int = 5

    OUTPUTS_DIR: Path = BASE_DIR / "outputs"
    DOCUMENTS_DIR: Path = OUTPUTS_DIR / "documents"
    LOGS_DIR: Path = OUTPUTS_DIR / "logs"
    MEMORY_DIR: Path = OUTPUTS_DIR / "memory"
    MEMORY_FILE: Path = MEMORY_DIR / "history.json"

    MAX_REFLECTION_INSERTIONS: int = int(os.getenv("MAX_REFLECTION_INSERTIONS", "2"))

    def ensure_directories(self) -> None:
        """Create all output directories if they do not already exist."""
        for directory in (self.OUTPUTS_DIR, self.DOCUMENTS_DIR, self.LOGS_DIR, self.MEMORY_DIR):
            directory.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_directories()
