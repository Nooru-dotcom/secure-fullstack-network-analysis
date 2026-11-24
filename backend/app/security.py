import os
import base64
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from jose import jwt, JWTError
from passlib.context import CryptContext
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from app.config import settings

# 1. Password Hashing (bcrypt)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """Hash plaintext password with bcrypt."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify plaintext password against bcrypt hash."""
    return pwd_context.verify(plain_password, hashed_password)

# 2. JWT Authentication
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Sign and create JWT with short expiration."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "iat": datetime.now(timezone.utc)})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """Decode and verify JWT."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError:
        return None

# 3. Field-Level AES-256-GCM Encryption / Decryption at rest
def _get_aes_key() -> bytes:
    try:
        return bytes.fromhex(settings.AES_KEY_HEX)
    except Exception:
        # Fallback pad or hash if key format is raw string
        raw = settings.AES_KEY_HEX.encode()
        if len(raw) < 32:
            return raw.ljust(32, b'0')
        return raw[:32]

def encrypt_sensitive_field(plaintext: str) -> str:
    """
    Encrypts sensitive data using AES-256-GCM authenticated cipher.
    Storage format: Base64( 12-byte IV + Ciphertext + 16-byte Auth Tag )
    """
    if not plaintext:
        return ""
    key = _get_aes_key()
    aesgcm = AESGCM(key)
    iv = os.urandom(12)  # 96-bit nonce/IV recommended for GCM
    ciphertext = aesgcm.encrypt(iv, plaintext.encode('utf-8'), None)
    # Combine IV + ciphertext (tag is appended to ciphertext by AESGCM)
    encrypted_payload = iv + ciphertext
    return base64.b64encode(encrypted_payload).decode('utf-8')

def decrypt_sensitive_field(encrypted_b64: str) -> str:
    """
    Decrypts AES-256-GCM encrypted field at rest.
    Verifies authenticity before releasing decrypted plaintext.
    """
    if not encrypted_b64:
        return ""
    try:
        key = _get_aes_key()
        aesgcm = AESGCM(key)
        raw_data = base64.b64decode(encrypted_b64.encode('utf-8'))
        iv = raw_data[:12]
        ciphertext_and_tag = raw_data[12:]
        decrypted_bytes = aesgcm.decrypt(iv, ciphertext_and_tag, None)
        return decrypted_bytes.decode('utf-8')
    except Exception as e:
        return f"[Decryption Error: {str(e)}]"
