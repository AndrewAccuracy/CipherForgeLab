from Crypto.Cipher import AES

from app.utils.encoding_utils import b64_to_bytes, bytes_to_b64
from app.utils.errors import CryptoServiceError
from app.utils.padding_utils import pkcs7_pad, pkcs7_unpad


def _validate_key_iv(key: str, iv: str) -> tuple[bytes, bytes]:
    key_bytes = key.encode("utf-8")
    iv_bytes = iv.encode("utf-8")
    if len(key_bytes) not in (16, 24, 32):
        raise CryptoServiceError("AES key length must be 16, 24, or 32 bytes")
    if len(iv_bytes) != 16:
        raise CryptoServiceError("AES CBC IV length must be 16 bytes")
    return key_bytes, iv_bytes


def aes_encrypt(text: str, key: str, iv: str) -> dict:
    key_bytes, iv_bytes = _validate_key_iv(key, iv)
    cipher = AES.new(key_bytes, AES.MODE_CBC, iv_bytes)
    ciphertext = cipher.encrypt(pkcs7_pad(text.encode("utf-8")))
    return {
        "mode": "CBC",
        "padding": "PKCS7",
        "plaintext": text,
        "ciphertext": bytes_to_b64(ciphertext),
    }


def aes_decrypt(ciphertext: str, key: str, iv: str) -> dict:
    key_bytes, iv_bytes = _validate_key_iv(key, iv)
    try:
        raw = b64_to_bytes(ciphertext)
        cipher = AES.new(key_bytes, AES.MODE_CBC, iv_bytes)
        plaintext = pkcs7_unpad(cipher.decrypt(raw)).decode("utf-8")
    except CryptoServiceError:
        raise
    except Exception as exc:
        raise CryptoServiceError("AES decrypt failed, check ciphertext/key/iv") from exc
    return {
        "mode": "CBC",
        "padding": "PKCS7",
        "ciphertext": ciphertext,
        "plaintext": plaintext,
    }
