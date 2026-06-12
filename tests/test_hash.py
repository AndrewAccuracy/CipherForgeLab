from app.crypto_core.hash_module import hash_text


def test_sha256_hello():
    result = hash_text("hello", "sha256")
    assert result["output"] == "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"


def test_ripemd160_exists():
    result = hash_text("hello", "ripemd160")
    assert len(result["output"]) == 40
