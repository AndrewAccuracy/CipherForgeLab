from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    body = response.json()
    assert response.status_code == 200
    assert body["code"] == 200
    assert body["algorithm"] == "platform"
    assert body["data"]["docs"] == "/docs"


def test_encoding_endpoints():
    encoded = client.post("/api/encoding/base64/encode", json={"text": "hello"}).json()
    assert encoded["data"]["output"] == "aGVsbG8="

    decoded = client.post("/api/encoding/base64/decode", json={"text": encoded["data"]["output"]}).json()
    assert decoded["data"]["output"] == "hello"

    utf8_encoded = client.post("/api/encoding/utf8/encode", json={"text": "网络安全"}).json()
    assert utf8_encoded["code"] == 200

    utf8_decoded = client.post("/api/encoding/utf8/decode", json={"text": utf8_encoded["data"]["hex"]}).json()
    assert utf8_decoded["data"]["output"] == "网络安全"


def test_hash_endpoints():
    for path, algorithm in [
        ("/api/hash/sha1", "SHA1"),
        ("/api/hash/sha256", "SHA256"),
        ("/api/hash/sha3", "SHA3-256"),
        ("/api/hash/ripemd160", "RIPEMD160"),
    ]:
        body = client.post(path, json={"text": "hello"}).json()
        assert body["code"] == 200
        assert body["algorithm"] == algorithm
        assert body["data"]["input"] == "hello"


def test_mac_and_kdf_endpoints():
    hmac_sha1 = client.post("/api/mac/hmac-sha1", json={"text": "hello", "key": "secret"}).json()
    assert hmac_sha1["algorithm"] == "HMAC-SHA1"

    hmac_sha256 = client.post("/api/mac/hmac-sha256", json={"text": "hello", "key": "secret"}).json()
    assert hmac_sha256["algorithm"] == "HMAC-SHA256"

    pbkdf2 = client.post(
        "/api/kdf/pbkdf2",
        json={"password": "password", "salt": "salt", "iterations": 1000, "dklen": 32},
    ).json()
    assert pbkdf2["algorithm"] == "PBKDF2-HMAC-SHA256"
    assert len(pbkdf2["data"]["output"]) == 64


def test_aes_endpoints():
    payload = {"text": "hello aes api", "key": "1234567890abcdef", "iv": "abcdef1234567890"}
    encrypted = client.post("/api/symmetric/aes/encrypt", json=payload).json()
    assert encrypted["algorithm"] == "AES"
    decrypted = client.post(
        "/api/symmetric/aes/decrypt",
        json={"ciphertext": encrypted["data"]["ciphertext"], "key": payload["key"], "iv": payload["iv"]},
    ).json()
    assert decrypted["data"]["plaintext"] == payload["text"]


def test_sm4_endpoints():
    payload = {"text": "hello sm4 api", "key": "1234567890abcdef", "iv": "abcdef1234567890"}
    encrypted = client.post("/api/symmetric/sm4/encrypt", json=payload).json()
    assert encrypted["algorithm"] == "SM4"
    decrypted = client.post(
        "/api/symmetric/sm4/decrypt",
        json={"ciphertext": encrypted["data"]["ciphertext"], "key": payload["key"], "iv": payload["iv"]},
    ).json()
    assert decrypted["data"]["plaintext"] == payload["text"]


def test_rc6_endpoints():
    payload = {"text": "hello rc6 api", "key": "1234567890abcdef", "iv": "abcdef1234567890"}
    encrypted = client.post("/api/symmetric/rc6/encrypt", json=payload).json()
    assert encrypted["algorithm"] == "RC6"
    decrypted = client.post(
        "/api/symmetric/rc6/decrypt",
        json={"ciphertext": encrypted["data"]["ciphertext"], "key": payload["key"], "iv": payload["iv"]},
    ).json()
    assert decrypted["data"]["plaintext"] == payload["text"]


def test_rsa_endpoints():
    keys = client.post("/api/rsa/generate").json()["data"]
    assert "BEGIN PUBLIC KEY" in keys["public_key_pem"]
    assert "BEGIN RSA PRIVATE KEY" in keys["private_key_pem"]

    plaintext = "hello rsa api"
    encrypted = client.post(
        "/api/rsa/encrypt",
        json={"plaintext": plaintext, "public_key_pem": keys["public_key_pem"]},
    ).json()
    assert encrypted["algorithm"] == "RSA-OAEP"

    decrypted = client.post(
        "/api/rsa/decrypt",
        json={"ciphertext": encrypted["data"]["ciphertext"], "private_key_pem": keys["private_key_pem"]},
    ).json()
    assert decrypted["data"]["plaintext"] == plaintext

    signed = client.post(
        "/api/rsa/sign",
        json={"message": plaintext, "private_key_pem": keys["private_key_pem"]},
    ).json()
    assert signed["algorithm"] == "RSA-SHA1"

    verified = client.post(
        "/api/rsa/verify",
        json={
            "message": plaintext,
            "signature": signed["data"]["signature"],
            "public_key_pem": keys["public_key_pem"],
        },
    ).json()
    assert verified["data"]["valid"] is True


def test_ecc_endpoints():
    generated = client.post("/api/ecc/generate").json()
    assert generated["algorithm"] == "ECC-160"
    assert len(generated["data"]["private_key_hex"]) == 40

    params = client.get("/api/ecc/parameters").json()
    assert params["algorithm"] == "ECC-160"
    assert params["data"]["name"] == "secp160r1"


def test_ecdsa_endpoints():
    generated = client.post("/api/ecdsa/generate").json()
    keys = generated["data"]
    assert generated["algorithm"] == "ECDSA"

    signed = client.post(
        "/api/ecdsa/sign",
        json={"message": "hello ecdsa api", "private_key_hex": keys["private_key_hex"]},
    ).json()
    assert signed["algorithm"] == "ECDSA"
    assert "r" in signed["data"]["signature"]

    verified = client.post(
        "/api/ecdsa/verify",
        json={
            "message": "hello ecdsa api",
            "signature": signed["data"]["signature"],
            "public_key": keys["public_key"],
        },
    ).json()
    assert verified["data"]["valid"] is True


def test_api_error_paths():
    invalid_b64 = client.post("/api/encoding/base64/decode", json={"text": "not_base64"}).json()
    assert invalid_b64["code"] == 400

    invalid_aes = client.post(
        "/api/symmetric/aes/encrypt",
        json={"text": "bad", "key": "short", "iv": "abcdef1234567890"},
    ).json()
    assert invalid_aes["code"] == 400

    invalid_validation = client.post("/api/hash/sha256", json={}).json()
    assert invalid_validation["code"] == 400


def test_endpoint_count_coverage():
    expected_routes = {
        ("GET", "/"),
        ("POST", "/api/encoding/base64/encode"),
        ("POST", "/api/encoding/base64/decode"),
        ("POST", "/api/encoding/utf8/encode"),
        ("POST", "/api/encoding/utf8/decode"),
        ("POST", "/api/hash/sha1"),
        ("POST", "/api/hash/sha256"),
        ("POST", "/api/hash/sha3"),
        ("POST", "/api/hash/ripemd160"),
        ("POST", "/api/mac/hmac-sha1"),
        ("POST", "/api/mac/hmac-sha256"),
        ("POST", "/api/kdf/pbkdf2"),
        ("POST", "/api/symmetric/aes/encrypt"),
        ("POST", "/api/symmetric/aes/decrypt"),
        ("POST", "/api/symmetric/sm4/encrypt"),
        ("POST", "/api/symmetric/sm4/decrypt"),
        ("POST", "/api/symmetric/rc6/encrypt"),
        ("POST", "/api/symmetric/rc6/decrypt"),
        ("POST", "/api/rsa/generate"),
        ("POST", "/api/rsa/encrypt"),
        ("POST", "/api/rsa/decrypt"),
        ("POST", "/api/rsa/sign"),
        ("POST", "/api/rsa/verify"),
        ("POST", "/api/ecc/generate"),
        ("GET", "/api/ecc/parameters"),
        ("POST", "/api/ecdsa/generate"),
        ("POST", "/api/ecdsa/sign"),
        ("POST", "/api/ecdsa/verify"),
    }
    app_routes = {(sorted(route.methods)[0], route.path) for route in app.routes if route.path in {item[1] for item in expected_routes}}
    assert expected_routes.issubset(app_routes)
    assert len(expected_routes) == 28
