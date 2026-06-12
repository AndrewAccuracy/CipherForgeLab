from app.crypto_core.aes_module import aes_decrypt, aes_encrypt


def test_aes_roundtrip():
    key = "1234567890abcdef"
    iv = "abcdef1234567890"
    encrypted = aes_encrypt("hello aes", key, iv)
    decrypted = aes_decrypt(encrypted["ciphertext"], key, iv)
    assert decrypted["plaintext"] == "hello aes"
