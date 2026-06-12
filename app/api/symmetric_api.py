from fastapi import APIRouter

from app.crypto_core.aes_module import aes_decrypt, aes_encrypt
from app.crypto_core.rc6_module import rc6_decrypt, rc6_encrypt
from app.crypto_core.sm4_module import sm4_decrypt, sm4_encrypt
from app.schemas.common import AESDecryptRequest, AESRequest, BlockCipherDecryptRequest, BlockCipherRequest
from app.utils.response import success_response

router = APIRouter(prefix="/api/symmetric", tags=["symmetric"])


@router.post("/aes/encrypt")
def api_aes_encrypt(request: AESRequest):
    return success_response("AES", aes_encrypt(request.text, request.key, request.iv))


@router.post("/aes/decrypt")
def api_aes_decrypt(request: AESDecryptRequest):
    return success_response("AES", aes_decrypt(request.ciphertext, request.key, request.iv))


@router.post("/sm4/encrypt")
def api_sm4_encrypt(request: BlockCipherRequest):
    return success_response("SM4", sm4_encrypt(request.text, request.key, request.iv))


@router.post("/sm4/decrypt")
def api_sm4_decrypt(request: BlockCipherDecryptRequest):
    return success_response("SM4", sm4_decrypt(request.ciphertext, request.key, request.iv))


@router.post("/rc6/encrypt")
def api_rc6_encrypt(request: BlockCipherRequest):
    return success_response("RC6", rc6_encrypt(request.text, request.key, request.iv))


@router.post("/rc6/decrypt")
def api_rc6_decrypt(request: BlockCipherDecryptRequest):
    return success_response("RC6", rc6_decrypt(request.ciphertext, request.key, request.iv))
