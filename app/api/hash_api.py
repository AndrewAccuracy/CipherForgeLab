from fastapi import APIRouter

from app.crypto_core.hash_module import hash_text
from app.crypto_core.hmac_module import hmac_digest
from app.crypto_core.pbkdf2_module import pbkdf2_derive
from app.schemas.common import KeyedTextRequest, PBKDF2Request, TextRequest
from app.utils.response import success_response

router = APIRouter(tags=["hash-mac-kdf"])


@router.post("/api/hash/sha1")
def api_sha1(request: TextRequest):
    return success_response("SHA1", hash_text(request.text, "sha1"))


@router.post("/api/hash/sha256")
def api_sha256(request: TextRequest):
    return success_response("SHA256", hash_text(request.text, "sha256"))


@router.post("/api/hash/sha3")
def api_sha3(request: TextRequest):
    return success_response("SHA3-256", hash_text(request.text, "sha3"))


@router.post("/api/hash/ripemd160")
def api_ripemd160(request: TextRequest):
    return success_response("RIPEMD160", hash_text(request.text, "ripemd160"))


@router.post("/api/mac/hmac-sha1")
def api_hmac_sha1(request: KeyedTextRequest):
    return success_response("HMAC-SHA1", hmac_digest(request.text, request.key, "sha1"))


@router.post("/api/mac/hmac-sha256")
def api_hmac_sha256(request: KeyedTextRequest):
    return success_response("HMAC-SHA256", hmac_digest(request.text, request.key, "sha256"))


@router.post("/api/kdf/pbkdf2")
def api_pbkdf2(request: PBKDF2Request):
    data = pbkdf2_derive(request.password, request.salt, request.iterations, request.dklen)
    return success_response("PBKDF2-HMAC-SHA256", data)
