# CipherForge Lab

**CipherForge Lab** is a FastAPI-based cryptographic algorithm laboratory for implementing, calling, testing, and benchmarking common network security algorithms through a unified HTTP interface.

中文说明：CipherForge Lab 是一个多算法密码服务实验平台，围绕编码、哈希、消息认证、密钥派生、对称加密、公钥密码和数字签名等功能，提供统一 JSON API、Swagger 文档、自动化测试、标准向量校验、性能基准测试和 LaTeX 报告材料。

Recommended repository name: `cipherforge-lab`

## Highlights

- Unified API response format: `code`, `message`, `algorithm`, `data`
- FastAPI service with customized Swagger documentation at `/docs`
- Modular crypto core for algorithm implementation and replacement
- Automated tests for API routes, success paths, and error handling
- Standard-vector validation for AES, SM4, hashes, RC6, and ECC consistency
- Benchmark script that exports raw CSV, summary CSV, and charts
- LaTeX report source and generated experiment materials

## Supported Algorithms

| Domain | Algorithms / Features |
| --- | --- |
| Encoding | Base64 encode/decode, UTF-8 encode/decode display |
| Hash | SHA1, SHA256, SHA3-256, RIPEMD160 |
| MAC / KDF | HMAC-SHA1, HMAC-SHA256, PBKDF2-HMAC-SHA256 |
| Symmetric encryption | AES-CBC, SM4-CBC, RC6-CBC |
| Public-key crypto | RSA-1024 key generation, RSA-OAEP encryption/decryption, ECC-160 key generation |
| Digital signature | RSA-SHA1 sign/verify, ECDSA sign/verify |
| Validation / analysis | pytest tests, standard-vector checks, batch benchmark, charts |

## Quick Start

### 1. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Start the API service

```bash
python run.py
```

After startup:

- Root endpoint: `http://127.0.0.1:8000/`
- Swagger UI: `http://127.0.0.1:8000/docs`

## API Examples

### SHA256

```bash
curl -X POST http://127.0.0.1:8000/api/hash/sha256 \
  -H "Content-Type: application/json" \
  -d '{"text":"hello"}'
```

Example response:

```json
{
  "code": 200,
  "message": "success",
  "algorithm": "SHA256",
  "data": {
    "input": "hello",
    "output": "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
  }
}
```

### AES-CBC encryption

```bash
curl -X POST http://127.0.0.1:8000/api/symmetric/aes/encrypt \
  -H "Content-Type: application/json" \
  -d '{"text":"hello aes","key":"1234567890abcdef","iv":"abcdef1234567890"}'
```

### HMAC-SHA256

```bash
curl -X POST http://127.0.0.1:8000/api/mac/hmac-sha256 \
  -H "Content-Type: application/json" \
  -d '{"text":"hello","key":"secret"}'
```

### ECDSA key generation

```bash
curl -X POST http://127.0.0.1:8000/api/ecdsa/generate
```

More examples are available in [`demo/curl_examples.txt`](demo/curl_examples.txt).

## Main Endpoints

| Feature | Endpoint |
| --- | --- |
| Base64 encode | `POST /api/encoding/base64/encode` |
| Base64 decode | `POST /api/encoding/base64/decode` |
| UTF-8 encode display | `POST /api/encoding/utf8/encode` |
| SHA256 hash | `POST /api/hash/sha256` |
| HMAC-SHA256 | `POST /api/mac/hmac-sha256` |
| PBKDF2 | `POST /api/kdf/pbkdf2` |
| AES encrypt/decrypt | `POST /api/symmetric/aes/encrypt`, `POST /api/symmetric/aes/decrypt` |
| SM4 encrypt/decrypt | `POST /api/symmetric/sm4/encrypt`, `POST /api/symmetric/sm4/decrypt` |
| RC6 encrypt/decrypt | `POST /api/symmetric/rc6/encrypt`, `POST /api/symmetric/rc6/decrypt` |
| RSA key generation | `POST /api/rsa/generate` |
| RSA encryption/decryption | `POST /api/rsa/encrypt`, `POST /api/rsa/decrypt` |
| RSA sign/verify | `POST /api/rsa/sign`, `POST /api/rsa/verify` |
| ECC parameters/key generation | `GET /api/ecc/parameters`, `POST /api/ecc/generate` |
| ECDSA key/sign/verify | `POST /api/ecdsa/generate`, `POST /api/ecdsa/sign`, `POST /api/ecdsa/verify` |

## Testing

Run the automated test suite:

```bash
python -m pytest
```

Current result:

```text
26 passed
```

Run standard-vector and consistency validation:

```bash
python -m scripts.verify_test_vectors
```

Current result:

```text
10/10 checks passed
```

## Benchmark

Run the batch benchmark:

```bash
python scripts/batch_benchmark.py
```

Generated files:

- Raw records: `report/tables/benchmark/benchmark_raw_results.csv`
- Summary table: `report/tables/benchmark/benchmark_summary.csv`
- Charts: `report/images/benchmark/`

## Report Materials

The project includes a complete LaTeX report and supporting figures:

- Main report source: `report/main.tex`
- Bibliography: `report/references.bib`
- Architecture figures: `report/images/`
- Benchmark tables: `report/tables/benchmark/`
- Generated PDF: `report/main.pdf` if included in the release/package

Compile with XeLaTeX:

```bash
latexmk -xelatex -interaction=nonstopmode -halt-on-error report/main.tex
```

## Project Structure

```text
crypto_midterm_project/
├── app/
│   ├── api/              # FastAPI routers
│   ├── crypto_core/      # Algorithm implementations and wrappers
│   ├── schemas/          # Request/response schemas
│   └── utils/            # Response, encoding, padding, and error helpers
├── demo/                 # Sample inputs and curl examples
├── docs/                 # System/API/test design notes
├── report/               # LaTeX report, figures, benchmark outputs
├── scripts/              # Benchmark and validation scripts
├── tests/                # pytest test suite
├── requirements.txt
└── run.py
```

## Security Notice

CipherForge Lab is designed for controlled implementation, testing, and analysis. It is **not** a production cryptographic service or a replacement for audited security libraries.

Some algorithms and parameters, including RSA-1024, SHA1, and 160-bit elliptic-curve settings, are included for coverage, compatibility, and experimental analysis. They should not be used as default choices in production systems.

## Suggested GitHub Metadata

- Repository name: `cipherforge-lab`
- Description: `A FastAPI-based cryptographic algorithm lab with unified APIs, tests, benchmarks, and report materials.`
- Topics: `cryptography`, `fastapi`, `network-security`, `aes`, `sm4`, `rsa`, `ecdsa`, `benchmark`, `pytest`
