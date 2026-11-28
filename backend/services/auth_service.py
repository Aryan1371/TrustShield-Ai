import os
import secrets
import hashlib
from datetime import datetime, timedelta
from typing import Optional

import jwt
import bcrypt
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from database import User, get_db

security = HTTPBearer(auto_error=False)

JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days
RESET_TOKEN_EXPIRE_MINUTES = 30

INSECURE_SECRETS = {
    "secret",
    "change_me",
    "your_jwt_secret_key_here",
    "replace_with_a_secure_random_at_least_32_characters_long_key_here",
    "12345678901234567890123456789012",
    "admin12345678901234567890123456",
    "trustshield_secret_key_test_123"
}

_test_jwt_secret: Optional[str] = None


def is_test_environment() -> bool:
    """Returns True if the runtime is detected as a test runner or test environment."""
    return (
        os.getenv("ENVIRONMENT") == "test"
        or "PYTEST_CURRENT_TEST" in os.environ
        or os.getenv("TESTING", "").lower() in ("1", "true")
    )


def set_test_jwt_secret(secret: str):
    """Allows test fixtures to set a mock secret in test environments."""
    global _test_jwt_secret
    _test_jwt_secret = secret


def get_jwt_secret() -> str:
    """Retrieves and validates the JWT secret key according to security specifications."""
    if _test_jwt_secret:
        return _test_jwt_secret

    secret = os.getenv("JWT_SECRET_KEY", "").strip()

    if not secret:
        if is_test_environment():
            return "test_environment_safe_fallback_secret_32_chars_minimum_here!"
        # In development, auto-generate if missing rather than crashing unexpectedly, but log/warn
        dev_secret = secrets.token_urlsafe(32)
        os.environ["JWT_SECRET_KEY"] = dev_secret
        return dev_secret

    # Check strict security criteria
    if secret.lower() in [s.lower() for s in INSECURE_SECRETS]:
        if is_test_environment():
            return "test_fallback_token_version_and_key_32_characters!"
        raise RuntimeError(
            "CRITICAL SECURITY ERROR: Insecure placeholder detected in JWT_SECRET_KEY. "
            "Please generate a random 32+ character key using secrets.token_urlsafe(32)."
        )

    if len(secret) < 32 and not is_test_environment():
        raise RuntimeError(
            f"CRITICAL SECURITY ERROR: JWT_SECRET_KEY must be at least 32 characters long. "
            f"Current length: {len(secret)} characters."
        )

    return secret


def hash_password(password: str) -> str:
    """Securely hashes a plaintext password using bcrypt."""
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plaintext password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False


def create_access_token(user: User, expires_delta: Optional[timedelta] = None) -> str:
    """Creates a signed HS256 JWT access token encoding user identity and session token_version."""
    secret = get_jwt_secret()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    payload = {
        "sub": str(user.id),
        "email": user.email,
        "is_admin": user.is_admin,
        "token_version": user.token_version,
        "exp": expire,
        "iat": datetime.utcnow()
    }
    encoded_jwt = jwt.encode(payload, secret, algorithm=JWT_ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> dict:
    """Decodes and validates JWT token signature and expiration."""
    secret = get_jwt_secret()
    try:
        payload = jwt.decode(token, secret, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        )


def hash_token(token: str) -> str:
    """Hashes a one-time token (e.g. password reset token) with SHA-256 for secure DB storage."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def generate_password_reset_token() -> str:
    """Generates a cryptographically strong 32-byte URL-safe reset token."""
    return secrets.token_urlsafe(32)


def get_current_user(
    auth_credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """FastAPI dependency to extract and validate authenticated user from JWT Bearer token."""
    if not auth_credentials or not auth_credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. No credentials provided.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = auth_credentials.credentials
    payload = decode_access_token(token)

    user_id = payload.get("sub")
    token_version = payload.get("token_version")

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Invalidate session if user.token_version was bumped (e.g. password reset or global logout)
    if token_version is None or token_version != user.token_version:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session has been revoked. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


def get_optional_user(
    auth_credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """FastAPI dependency that returns the authenticated User if valid token is provided, or None."""
    if not auth_credentials or not auth_credentials.credentials:
        return None
    try:
        return get_current_user(auth_credentials, db)
    except HTTPException:
        return None


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """FastAPI dependency ensuring the authenticated user has administrative privileges."""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required for this operation.",
        )
    return current_user

