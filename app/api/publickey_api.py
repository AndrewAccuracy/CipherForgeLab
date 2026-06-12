from fastapi import APIRouter

from app.crypto_core.ecc_module import curve_parameters, generate_ecc_keypair
from app.crypto_core.ecdsa_module import ecdsa_generate_keypair, ecdsa_sign, ecdsa_verify
from app.crypto_core.rsa_module import (
    generate_rsa_keypair,
    rsa_decrypt,
    rsa_encrypt,
    rsa_sha1_sign,
    rsa_sha1_verify,
)
from app.schemas.common import ECDSASignRequest, ECDSAVerifyRequest, RSADecryptRequest, RSAEncryptRequest, RSASignRequest, RSAVerifyRequest
from app.utils.response import success_response

router = APIRouter(tags=["public-key"])


@router.post("/api/rsa/generate")
def api_rsa_generate():
    return success_response("RSA-1024", generate_rsa_keypair())


@router.post("/api/rsa/encrypt")
def api_rsa_encrypt(request: RSAEncryptRequest):
    return success_response("RSA-OAEP", rsa_encrypt(request.plaintext, request.public_key_pem))


@router.post("/api/rsa/decrypt")
def api_rsa_decrypt(request: RSADecryptRequest):
    return success_response("RSA-OAEP", rsa_decrypt(request.ciphertext, request.private_key_pem))


@router.post("/api/rsa/sign")
def api_rsa_sign(request: RSASignRequest):
    return success_response("RSA-SHA1", rsa_sha1_sign(request.message, request.private_key_pem))


@router.post("/api/rsa/verify")
def api_rsa_verify(request: RSAVerifyRequest):
    return success_response("RSA-SHA1", rsa_sha1_verify(request.message, request.signature, request.public_key_pem))


@router.post("/api/ecc/generate")
def api_ecc_generate():
    return success_response("ECC-160", generate_ecc_keypair())


@router.get("/api/ecc/parameters")
def api_ecc_parameters():
    return success_response("ECC-160", curve_parameters())


@router.post("/api/ecdsa/generate")
def api_ecdsa_generate():
    return success_response("ECDSA", ecdsa_generate_keypair())


@router.post("/api/ecdsa/sign")
def api_ecdsa_sign(request: ECDSASignRequest):
    return success_response("ECDSA", ecdsa_sign(request.message, request.private_key_hex))


@router.post("/api/ecdsa/verify")
def api_ecdsa_verify(request: ECDSAVerifyRequest):
    return success_response("ECDSA", ecdsa_verify(request.message, request.signature.model_dump(), request.public_key.model_dump()))
