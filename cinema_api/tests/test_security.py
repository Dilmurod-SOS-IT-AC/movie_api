import pytest

from app.exceptions import AuthError
from app.security import (create_access_token, decode_access_token, hash_password, 
                            verify_password)

def test_password_is_not_stored_as_plain_text():
    hashed = hash_password("password123")
    assert "password123" not in hashed

def test_same_pass_diff_hashes():
    assert hash_password("password123") != hash_password("password123")


def test_verify_password():
    hashed = hash_password("password123")
    assert verify_password("password123", hashed)
    assert not verify_password("password124", hashed)


def test_token_round_trip():
    assert decode_access_token(create_access_token(42)) == 42


def test_broken_token():
    with pytest.raises(AuthError):
        decode_access_token("junk")
