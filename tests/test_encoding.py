from app.crypto_core.encoding_module import base64_decode, base64_encode, utf8_decode, utf8_encode


def test_base64_roundtrip():
    encoded = base64_encode("hello")
    assert encoded["output"] == "aGVsbG8="
    assert base64_decode(encoded["output"])["output"] == "hello"


def test_utf8_encode_decode():
    encoded = utf8_encode("网络安全")
    assert utf8_decode(encoded["hex"])["output"] == "网络安全"
