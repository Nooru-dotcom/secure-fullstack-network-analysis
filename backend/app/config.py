import os
from dotenv import load_dotenv

load_dotenv()


def required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Required environment variable {name} is missing.")
    return value


def env_bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


class Settings:
    APP_NAME = os.getenv("APP_NAME", "Secure Full-Stack Web Application")
    ENV = os.getenv("ENV", "production").strip().lower()

    HOST = os.getenv("HOST", "127.0.0.1")
    PORT = int(os.getenv("PORT", "8000"))

    # Health endpoint IP: LAB_IP wins, then the address of LAB_INTERFACE,
    # then the address of the default-route interface (Docker), then the fallback.
    LAB_IP = os.getenv("LAB_IP", "").strip()
    LAB_INTERFACE = os.getenv("LAB_INTERFACE", "enp0s8")
    LAB_IP_FALLBACK = os.getenv("LAB_IP_FALLBACK", "192.168.56.20")

    # Which peers may set X-Forwarded-* headers (the Nginx reverse proxy only).
    FORWARDED_ALLOW_IPS = os.getenv("FORWARDED_ALLOW_IPS", "127.0.0.1")

    # SQLite is for local development only; VM2 and Docker use PostgreSQL.
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./local_app.db")
    if ENV == "production" and DATABASE_URL.startswith("sqlite"):
        raise RuntimeError(
            "DATABASE_URL must point at PostgreSQL/MySQL when ENV=production."
        )

    JWT_SECRET_KEY = required_env("JWT_SECRET_KEY")
    if len(JWT_SECRET_KEY.encode("utf-8")) < 32:
        raise RuntimeError("JWT_SECRET_KEY must contain at least 32 bytes.")

    JWT_ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15"))

    AES_KEY_HEX = required_env("AES_KEY_HEX")
    try:
        _aes_key = bytes.fromhex(AES_KEY_HEX)
    except ValueError as exc:
        raise RuntimeError("AES_KEY_HEX must be valid hexadecimal.") from exc

    if len(_aes_key) != 32:
        raise RuntimeError("AES_KEY_HEX must decode to exactly 32 bytes.")

    COOKIE_NAME = "access_token"
    # Secure by default. Only set COOKIE_SECURE=false for plain-HTTP local development.
    COOKIE_SECURE = env_bool("COOKIE_SECURE", True)
    COOKIE_HTTPONLY = True
    COOKIE_SAMESITE = "strict"

    # Optional first-admin bootstrap. Public registration can only create role "user".
    ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "").strip()
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "").strip()
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")


settings = Settings()
