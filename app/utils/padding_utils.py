from Crypto.Util.Padding import pad, unpad


def pkcs7_pad(data: bytes, block_size: int = 16) -> bytes:
    return pad(data, block_size)


def pkcs7_unpad(data: bytes, block_size: int = 16) -> bytes:
    return unpad(data, block_size)
