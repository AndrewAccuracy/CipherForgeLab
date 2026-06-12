# 接口设计说明

系统采用 FastAPI 提供 HTTP JSON 接口，所有接口统一返回 `code`、`message`、`algorithm` 和 `data` 字段。

## 返回格式

成功示例：

```json
{
  "code": 200,
  "message": "success",
  "algorithm": "SHA256",
  "data": {
    "input": "hello",
    "output": "2cf24d..."
  }
}
```

失败示例：

```json
{
  "code": 400,
  "message": "AES key length must be 16, 24, or 32 bytes",
  "algorithm": "unknown",
  "data": null
}
```

## 第一版接口

| 模块 | 接口 |
| --- | --- |
| 编码 | `/api/encoding/base64/encode` |
| 编码 | `/api/encoding/base64/decode` |
| 编码 | `/api/encoding/utf8/encode` |
| 编码 | `/api/encoding/utf8/decode` |
| 哈希 | `/api/hash/sha1` |
| 哈希 | `/api/hash/sha256` |
| 哈希 | `/api/hash/sha3` |
| 哈希 | `/api/hash/ripemd160` |
| 消息认证 | `/api/mac/hmac-sha1` |
| 消息认证 | `/api/mac/hmac-sha256` |
| 密钥派生 | `/api/kdf/pbkdf2` |
| 对称加密 | `/api/symmetric/aes/encrypt` |
| 对称加密 | `/api/symmetric/aes/decrypt` |
| 对称加密 | `/api/symmetric/sm4/encrypt` |
| 对称加密 | `/api/symmetric/sm4/decrypt` |
| 对称加密 | `/api/symmetric/rc6/encrypt` |
| 对称加密 | `/api/symmetric/rc6/decrypt` |
| 公钥密码 | `/api/rsa/generate` |
| 公钥密码 | `/api/rsa/encrypt` |
| 公钥密码 | `/api/rsa/decrypt` |
| 数字签名 | `/api/rsa/sign` |
| 数字签名 | `/api/rsa/verify` |
| 公钥密码 | `/api/ecc/generate` |
| 公钥密码 | `/api/ecc/parameters` |
| 数字签名 | `/api/ecdsa/generate` |
| 数字签名 | `/api/ecdsa/sign` |
| 数字签名 | `/api/ecdsa/verify` |
