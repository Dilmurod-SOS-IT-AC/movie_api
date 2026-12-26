import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from app.config import settings
from app.exceptions import AuthError

ITERATIONS = 200_000

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), ITERATIONS) 
    return f"pbkdf2_sha256${ITERATIONS}${salt}${digest.hex()}"

def verify_password(password: str, stored_hash: str) -> bool:
    _, iterations, salt, expected = stored_hash.split("$")
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), int(iterations))
    return hmac.compare_digest(digest.hex(), expected)

def create_access_token(user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {'sub': str(user_id), 'exp': expire}
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)

def decode_access_token(token: str) -> int:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        return int(payload['sub'])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise AuthError("Неверный или просроченный токен")
