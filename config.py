"""
Configuration management for ConvoSphere
"""

from pathlib import Path
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings management"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application
    APP_NAME: str = "ConvoSphere"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"

    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_RELOAD: bool = True
    CORS_ORIGINS: str = "*"
    MAX_UPLOAD_MB: int = 25

    # Paths (config.py lives in the repo root, so parent = project root)
    PROJECT_ROOT: Path = Path(__file__).resolve().parent
    DATA_DIR: Path = PROJECT_ROOT / "data"
    MODELS_DIR: Path = PROJECT_ROOT / "models"
    LOGS_DIR: Path = PROJECT_ROOT / "logs"
    UPLOAD_DIR: Path = DATA_DIR / "uploads"

    # Speech Recognition
    AUDIO_SAMPLE_RATE: int = 16000
    AUDIO_FORMATS: list = ["wav", "mp3", "m4a", "flac", "ogg"]

    # Text Processing
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 100
    MIN_CHUNK_SIZE: int = 100

    # Embeddings (Gemini API)
    EMBEDDING_MODEL: str = "gemini-embedding-001"
    EMBEDDING_DIMENSION: int = 768
    BATCH_SIZE: int = 32

    # Vector Database (FAISS)
    FAISS_INDEX_PATH: Path = PROJECT_ROOT / "models" / "faiss_index"
    FAISS_METADATA_PATH: Path = PROJECT_ROOT / "models" / "metadata.json"
    FAISS_ENABLE_GPU: bool = False

    # LLM Configuration
    LLM_PROVIDER: Literal["openai", "gemini", "groq"] = "groq"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.1-8b-instant"
    GROQ_WHISPER_MODEL: str = "whisper-large-v3-turbo"

    # LLM Parameters
    MAX_TOKENS: int = 2000
    TEMPERATURE: float = 0.7
    TOP_P: float = 0.9
    TOP_K: int = 40

    # RAG Configuration
    RETRIEVAL_TOP_K: int = 5
    SIMILARITY_THRESHOLD: float = 0.4
    CONTEXT_WINDOW_SIZE: int = 2000

    # Analysis Settings
    SENTIMENT_LABELS: list = ["positive", "neutral", "negative"]
    ACTION_ITEM_CONFIDENCE_THRESHOLD: float = 0.6

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    # Performance
    ENABLE_CACHING: bool = True
    CACHE_TTL: int = 3600
    ENABLE_ASYNC_PROCESSING: bool = True
    MAX_WORKERS: int = 4

    # Timeouts
    TRANSCRIPTION_TIMEOUT: int = 300
    LLM_TIMEOUT: int = 120
    EMBEDDING_TIMEOUT: int = 60

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create necessary directories
        self.LOGS_DIR.mkdir(exist_ok=True, parents=True)
        self.DATA_DIR.mkdir(exist_ok=True, parents=True)
        self.MODELS_DIR.mkdir(exist_ok=True, parents=True)
        self.UPLOAD_DIR.mkdir(exist_ok=True, parents=True)


# Global settings instance
settings = Settings()

# Validate API keys