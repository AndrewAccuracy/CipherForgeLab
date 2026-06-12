from app.crypto_core.rsa_module import generate_rsa_keypair, rsa_decrypt, rsa_encrypt, rsa_sha1_sign, rsa_sha1_verify


def test_rsa_encrypt_decrypt():
    keys = generate_rsa_keypair()
    encrypted = rsa_encrypt("hello rsa", keys["public_key_pem"])
    decrypted = rsa_decrypt(encrypted["ciphertext"], keys["private_key_pem"])
    assert decrypted["plaintext"] == "hello rsa"


def test_rsa_sha1_sign_verify():
    keys = generate_rsa_keypair()
    signed = rsa_sha1_sign("hello rsa", keys["private_key_pem"])
    verified = rsa_sha1_verify("hello rsa", signed["signature"], keys["public_key_pem"])
    assert verified["valid"] is True
