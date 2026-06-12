from Crypto.Cipher import PKCS1_OAEP
from Crypto.Hash import SHA1
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15

from app.utils.encoding_utils import b64_to_bytes, bytes_to_b64
from app.utils.errors import CryptoServiceError


def generate_rsa_keypair(bits: int = 1024) -> dict:
    if bits != 1024:
        raise CryptoServiceError("first version only supports RSA-1024")
    key = RSA.generate(bits)
    return {
        "bits": bits,
        "private_key_pem": key.export_key().decode("ascii"),
        "public_key_pem": key.publickey().export_key().decode("ascii"),
    }


def rsa_encrypt(plaintext: str, public_key_pem: str) -> dict:
    try:
        public_key = RSA.import_key(public_key_pem)
        cipher = PKCS1_OAEP.new(public_key)
        ciphertext = cipher.encrypt(plaintext.encode("utf-8"))
    except Exception as exc:
        raise CryptoServiceError("RSA encrypt failed, check public key and plaintext length") from exc
    return {"plaintext": plaintext, "ciphertext": bytes_to_b64(ciphertext)}


def rsa_decrypt(ciphertext: str, private_key_pem: str) -> dict:
    try:
        private_key = RSA.import_key(private_key_pem)
        cipher = PKCS1_OAEP.new(private_key)
        plaintext = cipher.decrypt(b64_to_bytes(ciphertext)).decode("utf-8")
    except Exception as exc:
        raise CryptoServiceError("RSA decrypt failed, check private key or ciphertext") from exc
    return {"ciphertext": ciphertext, "plaintext": plaintext}


def rsa_sha1_sign(message: str, private_key_pem: str) -> dict:
    try:
        private_key = RSA.import_key(private_key_pem)
        digest = SHA1.new(message.encode("utf-8"))
        signature = pkcs1_15.new(private_key).sign(digest)
    except Exception as exc:
        raise CryptoServiceError("RSA-SHA1 sign failed, check private key") from exc
    return {"message": message, "signature": bytes_to_b64(signature)}


def rsa_sha1_verify(message: str, signature: str, public_key_pem: str) -> dict:
    try:
        public_key = RSA.import_key(public_key_pem)
        digest = SHA1.new(message.encode("utf-8"))
        pkcs1_15.new(public_key).verify(digest, b64_to_bytes(signature))
        valid = True
    except Exception:
        valid = False
    return {"message": message, "valid": valid}
