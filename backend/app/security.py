import os
import base64

import bcrypt
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any

from jose import jwt, JWTError
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.config import settings


BCRYPT_ROUNDS = 12


def hash_password(password: str) -> str:
    # bcrypt generates a random salt per password and stores it inside the hash.
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt(rounds=BCRYPT_ROUNDS)
    ).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8")
        )
    except ValueError:
        # Malformed stored hash or over-long password: treat as a failed login.
        return False


def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None
) -> str:
    to_encode = data.copy()
    now = datetime.now(timezone.utc)
    expire = now + (
        expires_delta
        or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    to_encode.update({
        "exp": expire,
        "iat": now
    })

    return jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    try:
        return jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
    except JWTError:
        return None


def _get_aes_key() -> bytes:
    key = bytes.fromhex(settings.AES_KEY_HEX)

    if len(key) != 32:
        raise RuntimeError("AES-256-GCM requires an exactly 32-byte key.")

    return key


def encrypt_sensitive_field(plaintext: str) -> str:
    if not plaintext:
        return ""

    aesgcm = AESGCM(_get_aes_key())
    nonce = os.urandom(12)

    ciphertext = aesgcm.encrypt(
        nonce,
        plaintext.encode("utf-8"),
        None
    )

    return base64.b64encode(nonce + ciphertext).decode("utf-8")


def decrypt_sensitive_field(encrypted_b64: str) -> str:
    if not encrypted_b64:
        return ""

    try:
        raw_data = base64.b64decode(
            encrypted_b64.encode("utf-8"),
            validate=True
        )

        if len(raw_data) < 28:
            raise ValueError("Encrypted payload is too short.")

        nonce = raw_data[:12]
        ciphertext_and_tag = raw_data[12:]

        aesgcm = AESGCM(_get_aes_key())

        plaintext = aesgcm.decrypt(
            nonce,
            ciphertext_and_tag,
            None
        )

        return plaintext.decode("utf-8")

    except Exception as exc:
        raise ValueError(
            "Sensitive field decryption failed. Check the encryption key "
            "and stored data integrity."
        ) from exc
