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
    digest = hashlib.pbkdf2_hmac("sha256", password.encode, salt.encode(), int(iterations))
    return hmac.compare_digest(digest.hex(), expected)

def create_access_token(user_id: int) -> str:
    pass

def decode_access_token(token: str) -> int:
    pass