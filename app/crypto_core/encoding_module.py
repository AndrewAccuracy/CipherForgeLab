import base64

from app.utils.encoding_utils import b64_to_bytes
from app.utils.errors import CryptoServiceError


def base64_encode(text: str) -> dict:
    raw = text.encode("utf-8")
    encoded = base64.b64encode(raw).decode("ascii")
    return {"input": text, "output": encoded}


def base64_decode(text: str) -> dict:
    try:
        decoded = b64_to_bytes(text).decode("utf-8")
    except Exception as exc:
        raise CryptoServiceError("invalid base64 or utf-8 input") from exc
    return {"input": text, "output": decoded}


def utf8_encode(text: str) -> dict:
    raw = text.encode("utf-8")
    return {
        "input": text,
        "hex": raw.hex(),
        "bytes": list(raw),
    }


def utf8_decode(hex_text: str) -> dict:
    try:
        decoded = bytes.fromhex(hex_text).decode("utf-8")
    except Exception as exc:
        raise CryptoServiceError("invalid utf-8 hex input") from exc
    return {"input": hex_text, "output": decoded}
