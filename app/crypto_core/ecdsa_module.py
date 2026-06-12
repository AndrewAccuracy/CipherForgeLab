import hashlib
import secrets

from app.crypto_core.ecc_module import CURVE, generate_ecc_keypair, parse_private_key, parse_public_key, scalar_mult
from app.utils.errors import CryptoServiceError


def _inverse(value: int, modulus: int) -> int:
    if value % modulus == 0:
        raise CryptoServiceError("inverse does not exist")
    return pow(value, -1, modulus)


def _hash_to_int(message: str) -> int:
    digest = hashlib.sha1(message.encode("utf-8")).digest()
    return int.from_bytes(digest, "big")


def ecdsa_generate_keypair() -> dict:
    return generate_ecc_keypair()


def ecdsa_sign(message: str, private_key_hex: str) -> dict:
    private_key = parse_private_key(private_key_hex)
    n = CURVE["n"]
    z = _hash_to_int(message)

    for _ in range(128):
        k = secrets.randbelow(n - 1) + 1
        point = scalar_mult(k)
        if point is None:
            continue
        r = point[0] % n
        if r == 0:
            continue
        s = (_inverse(k, n) * (z + r * private_key)) % n
        if s != 0:
            return {
                "curve": CURVE["name"],
                "hash": "SHA1",
                "message": message,
                "signature": {"r": f"{r:040x}", "s": f"{s:040x}"},
            }

    raise CryptoServiceError("ECDSA sign failed")


def ecdsa_verify(message: str, signature: dict, public_key: dict) -> dict:
    try:
        r = int(signature["r"], 16)
        s = int(signature["s"], 16)
    except Exception as exc:
        raise CryptoServiceError("invalid ECDSA signature") from exc

    n = CURVE["n"]
    if not (1 <= r < n and 1 <= s < n):
        return {"curve": CURVE["name"], "hash": "SHA1", "message": message, "valid": False}

    q = parse_public_key(public_key)
    z = _hash_to_int(message)
    w = _inverse(s, n)
    u1 = (z * w) % n
    u2 = (r * w) % n
    point1 = scalar_mult(u1)
    point2 = scalar_mult(u2, q)

    # Local import avoids exposing point addition as part of the public module surface.
    from app.crypto_core.ecc_module import _point_add

    point = _point_add(point1, point2)
    valid = point is not None and point[0] % n == r
    return {"curve": CURVE["name"], "hash": "SHA1", "message": message, "valid": valid}
