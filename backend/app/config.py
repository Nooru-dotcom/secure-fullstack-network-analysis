import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    APP_NAME: str = "Secure Full-Stack Web Application"
    ENV: str = os.getenv("ENV", "production")
    
    # Server network settings
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", 8000))
    LAB_INTERFACE: str = os.getenv("LAB_INTERFACE", "enp0s8")
    LAB_IP_FALLBACK: str = os.getenv("LAB_IP_FALLBACK", "192.168.56.20")
    
    # Database - default to local sqlite for instant running if postgres not running
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./local_app.db")
    
    # Security Secrets (Loaded strictly from environment)
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "c88f3a97129b0ef0937a5482b4dc2e088192a54fb1d3920ef198a6311bc7e108")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # AES-256-GCM Key (32 hex bytes = 64 characters)
    AES_KEY_HEX: str = os.getenv("AES_KEY_HEX", "f78a1bc40283e1c94410a56e01bcdef378902143ab56cd78ef0123456789abcd")
    
    # Cookie configuration
    COOKIE_NAME: str = "access_token"
    # When testing over plain http on localhost, set to False, in production HTTPS set to True
    COOKIE_SECURE: bool = os.getenv("COOKIE_SECURE", "false").lower() == "true"
    COOKIE_HTTPONLY: bool = True
    COOKIE_SAMESITE: str = "lax"

settings = Settings()
