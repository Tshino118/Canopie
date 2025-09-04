from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    app_name: str = "Document Summarizer BFF"
    debug: bool = False
    api_prefix: str = "/api/v1"
    
    # LLM Configuration
    llm_provider: str = os.getenv("LLM_PROVIDER", "ollama")
    
    # Gemini Configuration
    gemini_api_key: Optional[str] = os.getenv("GEMINI_API_KEY")
    gemini_model: str = "gemini-pro"
    
    # OpenAI Configuration
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    openai_model: str = "gpt-3.5-turbo"
    
    # Ollama Configuration
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://ollama:11434/v1")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama2")
    
    # Session Configuration
    session_secret_key: str = os.getenv("SESSION_SECRET_KEY", "your-secret-key-here")
    
    # File Processing
    upload_folder: str = "/app/uploads"
    summaries_folder: str = "/app/summaries"
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    
    allowed_extensions: set = {".pdf", ".docx", ".doc", ".txt"}
    
    # Backend Service URL (if separate backend exists)
    backend_url: Optional[str] = os.getenv("BACKEND_URL")
    
    class Config:
        env_file = ".env"

settings = Settings()