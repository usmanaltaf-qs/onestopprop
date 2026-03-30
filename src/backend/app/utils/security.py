from passlib.context import CryptContext
from typing import Optional
import secrets
import hashlib

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)


def hash_password(password: str) -> str:
    """Hash a password using bcrypt (truncate to 72 bytes for bcrypt limit)"""
    # Bcrypt only uses first 72 bytes
    truncated = password.encode('utf-8')[:72].decode('utf-8', errors='ignore')
    return pwd_context.hash(truncated)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    truncated = plain_password.encode('utf-8')[:72].decode('utf-8', errors='ignore')
    return pwd_context.verify(truncated, hashed_password)


def generate_token(length: int = 32) -> str:
    """Generate a secure random token"""
    return secrets.token_urlsafe(length)


def hash_token(token: str) -> str:
    """Create a hash of a token for storage"""
    return hashlib.sha256(token.encode()).hexdigest()


def generate_snooze_token(reminder_id: str, user_id: str) -> str:
    """Generate a unique token for snooze links in emails"""
    data = f"{reminder_id}:{user_id}:{secrets.token_hex(8)}"
    return hashlib.sha256(data.encode()).hexdigest()[:32]
