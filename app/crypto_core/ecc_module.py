import secrets
from typing import Optional

from app.utils.errors import CryptoServiceError


CURVE = {
    "name": "secp160r1",
    "p": int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF7FFFFFFF", 16),
    "a": int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF7FFFFFFC", 16),
    "b": int("1C97BEFC54BD7A8B65ACF89F81D4D4ADC565FA45", 16),
    "gx": int("4A96B5688EF573284664698968C38BB913CBFC82", 16),
    "gy": int("23A628553168947D59DCC912042351377AC5FB32", 16),
    "n": int("0100000000000000000001F4C8F927AED3CA752257", 16),
    "h": 1,
}

Point = Optional[tuple[int, int]]


def _inverse(value: int, modulus: int) -> int:
    if value % modulus == 0:
        raise CryptoServiceError("inverse does not exist")
    return pow(value, -1, modulus)


def _point_add(left: Point, right: Point) -> Point:
    if left is None:
        return right
    if right is None:
        return left

    p = CURVE["p"]
    x1, y1 = left
    x2, y2 = right

    if x1 == x2 and (y1 + y2) % p == 0:
        return None

    if left == right:
        slope = ((3 * x1 * x1 + CURVE["a"]) * _inverse(2 * y1, p)) % p
    else:
        slope = ((y2 - y1) * _inverse(x2 - x1, p)) % p

    x3 = (slope * slope - x1 - x2) % p
    y3 = (slope * (x1 - x3) - y1) % p
    return x3, y3


def scalar_mult(k: int, point: Point = None) -> Point:
    if point is None:
        point = (CURVE["gx"], CURVE["gy"])
    if k % CURVE["n"] == 0 or point is None:
        return None

    result = None
    addend = point
    while k:
        if k & 1:
            result = _point_add(result, addend)
        addend = _point_add(addend, addend)
        k >>= 1
    return result


def _hex160(value: int) -> str:
    return f"{value:040x}"


def parse_private_key(private_key_hex: str) -> int:
    try:
        private_key = int(private_key_hex, 16)
    except ValueError as exc:
        raise CryptoServiceError("invalid ECC private key hex") from exc
    if not 1 <= private_key < CURVE["n"]:
        raise CryptoServiceError("ECC private key out of range")
    return private_key


def parse_public_key(public_key: dict) -> tuple[int, int]:
    try:
        x = int(public_key["x"], 16)
        y = int(public_key["y"], 16)
    except Exception as exc:
        raise CryptoServiceError("invalid ECC public key") from exc

    p = CURVE["p"]
    if not (0 <= x < p and 0 <= y < p):
        raise CryptoServiceError("ECC public key point out of range")
    if (y * y - (x * x * x + CURVE["a"] * x + CURVE["b"])) % p != 0:
        raise CryptoServiceError("ECC public key is not on secp160r1")
    return x, y


def generate_ecc_keypair() -> dict:
    private_key = secrets.randbelow(CURVE["n"] - 1) + 1
    public_key = scalar_mult(private_key)
    if public_key is None:
        raise CryptoServiceError("ECC key generation failed")
    x, y = public_key
    return {
        "curve": CURVE["name"],
        "private_key_hex": _hex160(private_key),
        "public_key": {"x": _hex160(x), "y": _hex160(y)},
    }


def curve_parameters() -> dict:
    return {
        "name": CURVE["name"],
        "p": _hex160(CURVE["p"]),
        "a": _hex160(CURVE["a"]),
        "b": _hex160(CURVE["b"]),
        "gx": _hex160(CURVE["gx"]),
        "gy": _hex160(CURVE["gy"]),
        "n": f"{CURVE['n']:042x}",
        "h": CURVE["h"],
    }
