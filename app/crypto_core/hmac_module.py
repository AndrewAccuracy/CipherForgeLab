import hmac
import hashlib

from app.utils.errors import CryptoServiceError


def hmac_digest(text: str, key: str, algorithm: str) -> dict:
    normalized = algorithm.lower()
    if normalized == "sha1":
        digestmod = hashlib.sha1
        name = "HMAC-SHA1"
    elif normalized == "sha256":
        digestmod = hashlib.sha256
        name = "HMAC-SHA256"
    else:
        raise CryptoServiceError(f"unsupported hmac algorithm: {algorithm}")

    output = hmac.new(key.encode("utf-8"), text.encode("utf-8"), digestmod).hexdigest()
    return {"algorithm": name, "input": text, "key": key, "output": output}
