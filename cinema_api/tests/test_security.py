import pytest

from app.exceptions import AuthError
from app.security import (create_access_token, decode_access_token, hash_password, 
                            verify_password)

def test_password_is_not_stored_as_plain_text():
    hashed = hash_password("password123")
    assert "password123" not in hashed

def test_same_pass_diff_hashes():
    assert hash_password("password123") != hash_password("password123")