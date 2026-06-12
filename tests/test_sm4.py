from app.crypto_core.sm4_module import sm4_decrypt, sm4_encrypt


def test_sm4_roundtrip():
    key = "1234567890abcdef"
    iv = "abcdef1234567890"
    encrypted = sm4_encrypt("hello sm4", key, iv)
    decrypted = sm4_decrypt(encrypted["ciphertext"], key, iv)
    assert decrypted["plaintext"] == "hello sm4"
