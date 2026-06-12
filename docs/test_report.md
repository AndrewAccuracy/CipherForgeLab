# 测试报告

当前版本测试覆盖以下内容：

| 测试文件 | 覆盖内容 |
| --- | --- |
| `test_encoding.py` | Base64 与 UTF-8 编解码 |
| `test_hash.py` | SHA256 与 RIPEMD160 摘要 |
| `test_hmac_pbkdf2.py` | HMAC-SHA256 与 PBKDF2 输出长度 |
| `test_aes.py` | AES-CBC 加解密一致性 |
| `test_rsa.py` | RSA 加解密与 RSA-SHA1 签名验签 |
| `test_sm4.py` | SM4-CBC 加解密一致性 |
| `test_rc6.py` | RC6-CBC 加解密一致性 |
| `test_ecdsa.py` | ECC-160 密钥生成与 ECDSA 签名验签 |
| `test_api.py` | 28 个主要接口的成功路径与错误路径覆盖 |

运行命令：

```bash
pytest
```

当前结果：`26 passed`
