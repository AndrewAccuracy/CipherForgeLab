from app.utils.encoding_utils import b64_to_bytes, bytes_to_b64
from app.utils.errors import CryptoServiceError
from app.utils.padding_utils import pkcs7_pad, pkcs7_unpad

WORD_MASK = 0xFFFFFFFF
WORD_BYTES = 4
ROUNDS = 20
P32 = 0xB7E15163
Q32 = 0x9E3779B9


def _rotl(value: int, shift: int) -> int:
    shift &= 31
    return ((value << shift) | (value >> (32 - shift))) & WORD_MASK


def _rotr(value: int, shift: int) -> int:
    shift &= 31
    return ((value >> shift) | (value << (32 - shift))) & WORD_MASK


def _validate_key_iv(key: str, iv: str) -> tuple[bytes, bytes]:
    key_bytes = key.encode("utf-8")
    iv_bytes = iv.encode("utf-8")
    if len(key_bytes) not in (16, 24, 32):
        raise CryptoServiceError("RC6 key length must be 16, 24, or 32 bytes")
    if len(iv_bytes) != 16:
        raise CryptoServiceError("RC6 CBC IV length must be 16 bytes")
    return key_bytes, iv_bytes


def _key_schedule(key: bytes) -> list[int]:
    c = max(1, (len(key) + WORD_BYTES - 1) // WORD_BYTES)
    l_words = [0] * c
    for index in range(len(key) - 1, -1, -1):
        l_words[index // WORD_BYTES] = ((l_words[index // WORD_BYTES] << 8) + key[index]) & WORD_MASK

    t = 2 * ROUNDS + 4
    s_words = [P32]
    for index in range(1, t):
        s_words.append((s_words[index - 1] + Q32) & WORD_MASK)

    a = b = i = j = 0
    for _ in range(3 * max(c, t)):
        a = s_words[i] = _rotl((s_words[i] + a + b) & WORD_MASK, 3)
        b = l_words[j] = _rotl((l_words[j] + a + b) & WORD_MASK, (a + b) & 31)
        i = (i + 1) % t
        j = (j + 1) % c
    return s_words


def _encrypt_block(block: bytes, s_words: list[int]) -> bytes:
    a, b, c, d = [int.from_bytes(block[i * 4 : i * 4 + 4], "little") for i in range(4)]
    b = (b + s_words[0]) & WORD_MASK
    d = (d + s_words[1]) & WORD_MASK
    for i in range(1, ROUNDS + 1):
        t = _rotl((b * ((2 * b + 1) & WORD_MASK)) & WORD_MASK, 5)
        u = _rotl((d * ((2 * d + 1) & WORD_MASK)) & WORD_MASK, 5)
        a = (_rotl(a ^ t, u) + s_words[2 * i]) & WORD_MASK
        c = (_rotl(c ^ u, t) + s_words[2 * i + 1]) & WORD_MASK
        a, b, c, d = b, c, d, a
    a = (a + s_words[2 * ROUNDS + 2]) & WORD_MASK
    c = (c + s_words[2 * ROUNDS + 3]) & WORD_MASK
    return b"".join(word.to_bytes(4, "little") for word in [a, b, c, d])


def _decrypt_block(block: bytes, s_words: list[int]) -> bytes:
    a, b, c, d = [int.from_bytes(block[i * 4 : i * 4 + 4], "little") for i in range(4)]
    c = (c - s_words[2 * ROUNDS + 3]) & WORD_MASK
    a = (a - s_words[2 * ROUNDS + 2]) & WORD_MASK
    for i in range(ROUNDS, 0, -1):
        a, b, c, d = d, a, b, c
        u = _rotl((d * ((2 * d + 1) & WORD_MASK)) & WORD_MASK, 5)
        t = _rotl((b * ((2 * b + 1) & WORD_MASK)) & WORD_MASK, 5)
        c = (_rotr((c - s_words[2 * i + 1]) & WORD_MASK, t) ^ u) & WORD_MASK
        a = (_rotr((a - s_words[2 * i]) & WORD_MASK, u) ^ t) & WORD_MASK
    d = (d - s_words[1]) & WORD_MASK
    b = (b - s_words[0]) & WORD_MASK
    return b"".join(word.to_bytes(4, "little") for word in [a, b, c, d])


def _xor_block(left: bytes, right: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(left, right))


def rc6_encrypt(text: str, key: str, iv: str) -> dict:
    key_bytes, iv_bytes = _validate_key_iv(key, iv)
    s_words = _key_schedule(key_bytes)
    data = pkcs7_pad(text.encode("utf-8"), 16)
    previous = iv_bytes
    output = []
    for index in range(0, len(data), 16):
        block = _xor_block(data[index : index + 16], previous)
        encrypted = _encrypt_block(block, s_words)
        output.append(encrypted)
        previous = encrypted
    return {"mode": "CBC", "padding": "PKCS7", "plaintext": text, "ciphertext": bytes_to_b64(b"".join(output))}


def rc6_decrypt(ciphertext: str, key: str, iv: str) -> dict:
    key_bytes, iv_bytes = _validate_key_iv(key, iv)
    try:
        data = b64_to_bytes(ciphertext)
        if len(data) == 0 or len(data) % 16 != 0:
            raise ValueError("invalid block length")
        s_words = _key_schedule(key_bytes)
        previous = iv_bytes
        output = []
        for index in range(0, len(data), 16):
            block = data[index : index + 16]
            decrypted = _xor_block(_decrypt_block(block, s_words), previous)
            output.append(decrypted)
            previous = block
        plaintext = pkcs7_unpad(b"".join(output), 16).decode("utf-8")
    except CryptoServiceError:
        raise
    except Exception as exc:
        raise CryptoServiceError("RC6 decrypt failed, check ciphertext/key/iv") from exc
    return {"mode": "CBC", "padding": "PKCS7", "ciphertext": ciphertext, "plaintext": plaintext}
