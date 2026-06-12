from app.crypto_core.ecc_module import CURVE, generate_ecc_keypair, parse_public_key
from app.crypto_core.ecdsa_module import ecdsa_sign, ecdsa_verify


def test_ecc_generate_keypair_on_curve():
    keys = generate_ecc_keypair()
    assert keys["curve"] == CURVE["name"]
    point = parse_public_key(keys["public_key"])
    assert len(f"{point[0]:040x}") == 40


def test_ecdsa_sign_verify():
    keys = generate_ecc_keypair()
    signed = ecdsa_sign("hello ecdsa", keys["private_key_hex"])
    verified = ecdsa_verify("hello ecdsa", signed["signature"], keys["public_key"])
    assert verified["valid"] is True


def test_ecdsa_verify_rejects_modified_message():
    keys = generate_ecc_keypair()
    signed = ecdsa_sign("hello ecdsa", keys["private_key_hex"])
    verified = ecdsa_verify("changed", signed["signature"], keys["public_key"])
    assert verified["valid"] is False
