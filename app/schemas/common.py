from pydantic import BaseModel, Field


class TextRequest(BaseModel):
    text: str = Field(..., examples=["hello"])


class KeyedTextRequest(BaseModel):
    text: str = Field(..., examples=["hello"])
    key: str = Field(..., examples=["secret"])


class PBKDF2Request(BaseModel):
    password: str = Field(..., examples=["password"])
    salt: str = Field(..., examples=["salt"])
    iterations: int = Field(100000, ge=1, le=1000000)
    dklen: int = Field(32, ge=16, le=64)


class AESRequest(BaseModel):
    text: str = Field(..., examples=["hello"])
    key: str = Field(..., description="16/24/32 byte UTF-8 key", examples=["1234567890abcdef"])
    iv: str = Field(..., description="16 byte UTF-8 IV", examples=["abcdef1234567890"])


class AESDecryptRequest(BaseModel):
    ciphertext: str = Field(..., description="Base64 ciphertext")
    key: str = Field(..., description="16/24/32 byte UTF-8 key", examples=["1234567890abcdef"])
    iv: str = Field(..., description="16 byte UTF-8 IV", examples=["abcdef1234567890"])


class BlockCipherRequest(BaseModel):
    text: str = Field(..., examples=["hello block cipher"])
    key: str = Field(..., description="SM4 requires 16 bytes; RC6 supports 16/24/32 bytes", examples=["1234567890abcdef"])
    iv: str = Field(..., description="16 byte UTF-8 IV", examples=["abcdef1234567890"])


class BlockCipherDecryptRequest(BaseModel):
    ciphertext: str = Field(..., description="Base64 ciphertext")
    key: str = Field(..., description="SM4 requires 16 bytes; RC6 supports 16/24/32 bytes", examples=["1234567890abcdef"])
    iv: str = Field(..., description="16 byte UTF-8 IV", examples=["abcdef1234567890"])


class RSAEncryptRequest(BaseModel):
    plaintext: str = Field(..., examples=["hello rsa"])
    public_key_pem: str


class RSADecryptRequest(BaseModel):
    ciphertext: str = Field(..., description="Base64 ciphertext")
    private_key_pem: str


class RSASignRequest(BaseModel):
    message: str = Field(..., examples=["hello rsa"])
    private_key_pem: str


class RSAVerifyRequest(BaseModel):
    message: str = Field(..., examples=["hello rsa"])
    signature: str = Field(..., description="Base64 signature")
    public_key_pem: str


class ECCPublicKey(BaseModel):
    x: str = Field(..., description="hex x coordinate")
    y: str = Field(..., description="hex y coordinate")


class ECDSASignature(BaseModel):
    r: str = Field(..., description="hex r value")
    s: str = Field(..., description="hex s value")


class ECDSASignRequest(BaseModel):
    message: str = Field(..., examples=["hello ecdsa"])
    private_key_hex: str


class ECDSAVerifyRequest(BaseModel):
    message: str = Field(..., examples=["hello ecdsa"])
    signature: ECDSASignature
    public_key: ECCPublicKey
