from fastapi import APIRouter

from app.crypto_core.encoding_module import base64_decode, base64_encode, utf8_decode, utf8_encode
from app.schemas.common import TextRequest
from app.utils.response import success_response

router = APIRouter(prefix="/api/encoding", tags=["encoding"])


@router.post("/base64/encode")
def api_base64_encode(request: TextRequest):
    return success_response("Base64", base64_encode(request.text))


@router.post("/base64/decode")
def api_base64_decode(request: TextRequest):
    return success_response("Base64", base64_decode(request.text))


@router.post("/utf8/encode")
def api_utf8_encode(request: TextRequest):
    return success_response("UTF-8", utf8_encode(request.text))


@router.post("/utf8/decode")
def api_utf8_decode(request: TextRequest):
    return success_response("UTF-8", utf8_decode(request.text))
