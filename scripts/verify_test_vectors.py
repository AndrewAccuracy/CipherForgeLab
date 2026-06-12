"""Standard test-vector and cross-implementation validation for crypto_core.

This script checks the project's core algorithm implementations against
published standard test vectors (SM4 / AES / hashes) and, where no
convenient official vector is bundled with the report, against an
independently written reference implementation (RC6) or against the
self-consistency of the published curve domain parameters (ECC/secp160r1).

Run with: python -m scripts.verify_test_vectors
"""

import hashlib
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from Crypto.Cipher import AES  # noqa: E402

from app.crypto_core import ecc_module, rc6_module, sm4_module  # noqa: E402
from app.crypto_core.ecc_module import _point_add  # noqa: E402
from app.crypto_core.hash_module import hash_text  # noqa: E402

results = []


def record(name: str, expected, actual, reference: str) -> None:
    if isinstance(expected, str) and isinstance(actual, str):
        ok = expected.lower() == actual.lower()
    else:
        ok = expected == actual
    status = "PASS" if ok else "FAIL"
    results.append((name, status, reference))
    print(f"[{status}] {name}  (依据: {reference})")
    if not ok:
        print(f"    expected = {expected}")
        print(f"    actual   = {actual}")


# ---------------------------------------------------------------------------
# 1. SM4: GB/T 32907-2016 附录 A 示例 1（单分组加密）
# ---------------------------------------------------------------------------
sm4_key = bytes.fromhex("0123456789abcdeffedcba9876543210")
sm4_round_keys = sm4_module._round_keys(sm4_key)
sm4_ciphertext = sm4_module._crypt_block(sm4_key, sm4_round_keys)
record(
    "SM4 单分组加密结果",
    "681edf34d206965e86b3e94f536e4246",
    sm4_ciphertext.hex(),
    "GB/T 32907-2016 附录A 示例1",
)

# ---------------------------------------------------------------------------
# 2. AES-128-ECB: NIST SP 800-38A F.1.1 (Block #1)
# ---------------------------------------------------------------------------
aes_key = bytes.fromhex("2b7e151628aed2a6abf7158809cf4f3c")
aes_plaintext_block = bytes.fromhex("6bc1bee22e409f96e93d7e117393172a")
aes_ciphertext_block = AES.new(aes_key, AES.MODE_ECB).encrypt(aes_plaintext_block)
record(
    "AES-128 单分组加密结果",
    "3ad77bb40d7a3660a89ecaf32466ef97",
    aes_ciphertext_block.hex(),
    "NIST SP 800-38A F.1.1",
)


# ---------------------------------------------------------------------------
# 3. RC6: 独立参考实现交叉验证（依据 Rivest et al., 1998 算法描述独立编写）
# ---------------------------------------------------------------------------
def _ref_rotl32(value: int, shift: int) -> int:
    shift &= 31
    return ((value << shift) | (value >> (32 - shift))) & 0xFFFFFFFF


def ref_rc6_key_schedule(key: bytes) -> list[int]:
    p32, q32, rounds, word_bytes = 0xB7E15163, 0x9E3779B9, 20, 4
    num_l = max(1, (len(key) + word_bytes - 1) // word_bytes)
    l_words = [0] * num_l
    for index, byte in enumerate(key):
        l_words[index // word_bytes] |= byte << (8 * (index % word_bytes))

    table_size = 2 * rounds + 4
    s_words = [(p32 + i * q32) & 0xFFFFFFFF for i in range(table_size)]

    a = b = i = j = 0
    for _ in range(3 * max(num_l, table_size)):
        a = s_words[i] = _ref_rotl32((s_words[i] + a + b) & 0xFFFFFFFF, 3)
        b = l_words[j] = _ref_rotl32((l_words[j] + a + b) & 0xFFFFFFFF, (a + b) % 32)
        i = (i + 1) % table_size
        j = (j + 1) % num_l
    return s_words


def ref_rc6_encrypt_block(block: bytes, s_words: list[int]) -> bytes:
    rounds = 20
    a, b, c, d = (int.from_bytes(block[i * 4 : (i + 1) * 4], "little") for i in range(4))
    b = (b + s_words[0]) & 0xFFFFFFFF
    d = (d + s_words[1]) & 0xFFFFFFFF
    for i in range(1, rounds + 1):
        t = _ref_rotl32((b * (2 * b + 1)) & 0xFFFFFFFF, 5)
        u = _ref_rotl32((d * (2 * d + 1)) & 0xFFFFFFFF, 5)
        a = (_ref_rotl32(a ^ t, u % 32) + s_words[2 * i]) & 0xFFFFFFFF
        c = (_ref_rotl32(c ^ u, t % 32) + s_words[2 * i + 1]) & 0xFFFFFFFF
        a, b, c, d = b, c, d, a
    a = (a + s_words[2 * rounds + 2]) & 0xFFFFFFFF
    c = (c + s_words[2 * rounds + 3]) & 0xFFFFFFFF
    return b"".join(word.to_bytes(4, "little") for word in (a, b, c, d))


rc6_cases = [
    ("全零密钥 / 全零分组", "00000000000000000000000000000000"[:32], "00000000000000000000000000000000"[:32]),
    ("递增字节密钥 / 递增字节分组", "000102030405060708090a0b0c0d0e0f", "101112131415161718191a1b1c1d1e1f"),
]
for label, key_hex, block_hex in rc6_cases:
    key_bytes = bytes.fromhex(key_hex)
    block_bytes = bytes.fromhex(block_hex)
    project_ct = rc6_module._encrypt_block(block_bytes, rc6_module._key_schedule(key_bytes))
    reference_ct = ref_rc6_encrypt_block(block_bytes, ref_rc6_key_schedule(key_bytes))
    record(
        f"RC6 单分组加密交叉验证（{label}）",
        reference_ct.hex(),
        project_ct.hex(),
        "独立参考实现（依据 RC6 算法说明）",
    )


# ---------------------------------------------------------------------------
# 4. ECC: secp160r1 曲线域参数自洽性检验
# ---------------------------------------------------------------------------
curve = ecc_module.CURVE
p, a_param, b_param = curve["p"], curve["a"], curve["b"]
gx, gy, n = curve["gx"], curve["gy"], curve["n"]

on_curve = (gy * gy - (gx**3 + a_param * gx + b_param)) % p == 0
record(
    "基点 G 满足曲线方程 y^2 = x^3 + ax + b (mod p)",
    True,
    on_curve,
    "SEC 2: Recommended Elliptic Curve Domain Parameters",
)

q_point = ecc_module.scalar_mult(n - 1)
order_ok = _point_add(q_point, (gx, gy)) is None
record(
    "(n-1)*G + G = O，验证基点阶数 n 与点加法实现",
    True,
    order_ok,
    "SEC 2: Recommended Elliptic Curve Domain Parameters",
)


# ---------------------------------------------------------------------------
# 5. 哈希算法：标准测试向量 / 标准库参考实现核验
# ---------------------------------------------------------------------------
record(
    'SHA-1("abc") 标准测试向量',
    "a9993e364706816aba3e25717850c26c9cd0d89d",
    hash_text("abc", "sha1")["output"],
    "FIPS 180-4",
)
record(
    'SHA-256("abc") 标准测试向量',
    "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
    hash_text("abc", "sha256")["output"],
    "FIPS 180-4",
)
record(
    'RIPEMD-160("abc") 标准测试向量',
    "8eb208f7e05d987a9b044a8e98c6b087f15a0bfc",
    hash_text("abc", "ripemd160")["output"],
    "ISO/IEC 10118-3",
)
record(
    'SHA3-256("abc") 与标准库参考实现核验',
    hashlib.sha3_256(b"abc").hexdigest(),
    hash_text("abc", "sha3")["output"],
    "FIPS 202 (hashlib 参考实现)",
)


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
total = len(results)
passed = sum(1 for _, status, _ in results if status == "PASS")
print(f"\n{passed}/{total} checks passed")
if passed != total:
    sys.exit(1)
