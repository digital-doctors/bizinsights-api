import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Configuration
    SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-key-in-production")
    API_PREFIX = "/api/v1"
    
    # Cohere AI
    COHERE_API_KEY = os.getenv("COHERE_API_KEY")
    
    # Database (for production - use PostgreSQL/MongoDB)
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///bizinsights.db")
    
    # Rate Limiting
    RATE_LIMIT_FREE_TIER = 1000  # requests per month
    RATE_LIMIT_PRO_TIER = -1     # unlimited
    
    # File Upload
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}
    
    # Server
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 5000))
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
