import base64


def text_to_bytes(text: str, encoding: str = "utf-8") -> bytes:
    return text.encode(encoding)


def bytes_to_text(data: bytes, encoding: str = "utf-8") -> str:
    return data.decode(encoding)


def b64_to_bytes(text: str) -> bytes:
    return base64.b64decode(text, validate=True)


def bytes_to_b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")
