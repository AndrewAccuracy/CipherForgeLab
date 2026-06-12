from app.crypto_core.hmac_module import hmac_digest
from app.crypto_core.pbkdf2_module import pbkdf2_derive


def test_hmac_sha256():
    result = hmac_digest("hello", "secret", "sha256")
    assert len(result["output"]) == 64


def test_pbkdf2_length():
    result = pbkdf2_derive("password", "salt", 1000, 32)
    assert len(result["output"]) == 64
