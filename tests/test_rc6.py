from app.crypto_core.rc6_module import rc6_decrypt, rc6_encrypt


def test_rc6_roundtrip():
    key = "1234567890abcdef"
    iv = "abcdef1234567890"
    encrypted = rc6_encrypt("hello rc6", key, iv)
    decrypted = rc6_decrypt(encrypted["ciphertext"], key, iv)
    assert decrypted["plaintext"] == "hello rc6"
