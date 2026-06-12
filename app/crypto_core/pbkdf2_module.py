import hashlib


def pbkdf2_derive(password: str, salt: str, iterations: int, dklen: int) -> dict:
    derived = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        iterations,
        dklen,
    )
    return {
        "password": password,
        "salt": salt,
        "iterations": iterations,
        "dklen": dklen,
        "output": derived.hex(),
    }
