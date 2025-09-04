import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # BFF URLを環境変数から取得（Nginx経由でのアクセスを考慮）
    BFF_URL = os.getenv("BFF_URL", "http://bff:8000")
    # ブラウザからのアクセス用URL（Nginx経由）
    PUBLIC_API_URL = os.getenv("PUBLIC_API_URL", "/api/v1")
    API_PREFIX = ""
    
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS = [".pdf", ".docx", ".doc", ".txt"]
    
    PAGE_TITLE = "Document Summarizer"
    PAGE_ICON = "📄"
    
    @classmethod
    def get_api_url(cls, endpoint: str) -> str:
        # 内部通信用URL（サーバーサイド）
        return f"{cls.BFF_URL}/api/v1/{endpoint}"
    
    @classmethod
    def get_public_api_url(cls, endpoint: str) -> str:
        # ブラウザからのアクセス用URL（クライアントサイド）
        return f"{cls.PUBLIC_API_URL}/{endpoint}"

config = Config()