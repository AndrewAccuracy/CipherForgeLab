import hashlib

from Crypto.Hash import RIPEMD160

from app.utils.errors import CryptoServiceError


def hash_text(text: str, algorithm: str) -> dict:
    data = text.encode("utf-8")
    normalized = algorithm.lower()

    if normalized == "sha1":
        output = hashlib.sha1(data).hexdigest()
    elif normalized == "sha256":
        output = hashlib.sha256(data).hexdigest()
    elif normalized == "sha3":
        output = hashlib.sha3_256(data).hexdigest()
    elif normalized == "ripemd160":
        digest = RIPEMD160.new()
        digest.update(data)
        output = digest.hexdigest()
    else:
        raise CryptoServiceError(f"unsupported hash algorithm: {algorithm}")

    return {"input": text, "output": output}
