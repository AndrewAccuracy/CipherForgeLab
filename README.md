# CipherForge Lab（多算法密码服务平台）

CipherForge Lab 是一个基于 Python 与 FastAPI 构建的多算法密码服务实验平台。项目围绕网络信息安全风险技术编程的实现目标，对编码、哈希、消息认证、密钥派生、对称加密、公钥密码和数字签名等功能进行统一封装，并通过 HTTP JSON 接口、Swagger 文档、自动化测试、标准向量校验、批量基准测试和 LaTeX 报告形成完整的工程交付。

GitHub 仓库地址：[https://github.com/AndrewAccuracy/CipherForgeLab](https://github.com/AndrewAccuracy/CipherForgeLab)

## 项目特点

- 统一接口返回结构：`code`、`message`、`algorithm`、`data`
- 基于 FastAPI 提供 Web API 服务，并在 `/docs` 提供 Swagger 调试页面
- 按算法类别划分核心模块，便于维护、测试和扩展
- 覆盖正常路径、异常路径和接口可用性的 pytest 自动化测试
- 提供 AES、SM4、哈希算法、RC6 和 ECC 等标准向量或一致性校验脚本
- 支持批量基准测试，自动生成 CSV 数据和可视化图表
- 配套 LaTeX 论文源码、实验截图、系统设计图和性能分析材料

## 功能覆盖

| 功能域 | 已实现算法/功能 |
| --- | --- |
| 编码 | Base64 编解码、UTF-8 编解码展示 |
| 哈希 | SHA1、SHA256、SHA3-256、RIPEMD160 |
| 消息认证与密钥派生 | HMAC-SHA1、HMAC-SHA256、PBKDF2-HMAC-SHA256 |
| 对称加密 | AES-CBC、SM4-CBC、RC6-CBC |
| 公钥密码 | RSA-1024 密钥生成、RSA-OAEP 加解密、ECC-160 密钥生成 |
| 数字签名 | RSA-SHA1 签名验签、ECDSA 签名验签 |
| 测试与分析 | pytest 测试、标准向量校验、批量 benchmark、图表输出 |

## 快速开始

### 1. 创建虚拟环境

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. 安装依赖

```bash
python -m pip install -r requirements.txt
```

### 3. 启动服务

```bash
python run.py
```

启动后访问：

- 根路径：`http://127.0.0.1:8000/`
- Swagger 接口文档：`http://127.0.0.1:8000/docs`

## 接口调用示例

### SHA256 摘要

```bash
curl -X POST http://127.0.0.1:8000/api/hash/sha256 \
  -H "Content-Type: application/json" \
  -d '{"text":"hello"}'
```

返回示例：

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

### AES-CBC 加密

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

### ECDSA 密钥生成

```bash
curl -X POST http://127.0.0.1:8000/api/ecdsa/generate
```

更多命令行示例见 [`demo/curl_examples.txt`](demo/curl_examples.txt)。

## 主要接口

| 功能 | 接口 |
| --- | --- |
| Base64 编码 | `POST /api/encoding/base64/encode` |
| Base64 解码 | `POST /api/encoding/base64/decode` |
| UTF-8 编码展示 | `POST /api/encoding/utf8/encode` |
| SHA256 摘要 | `POST /api/hash/sha256` |
| HMAC-SHA256 | `POST /api/mac/hmac-sha256` |
| PBKDF2 | `POST /api/kdf/pbkdf2` |
| AES 加解密 | `POST /api/symmetric/aes/encrypt`、`POST /api/symmetric/aes/decrypt` |
| SM4 加解密 | `POST /api/symmetric/sm4/encrypt`、`POST /api/symmetric/sm4/decrypt` |
| RC6 加解密 | `POST /api/symmetric/rc6/encrypt`、`POST /api/symmetric/rc6/decrypt` |
| RSA 密钥生成 | `POST /api/rsa/generate` |
| RSA 加解密 | `POST /api/rsa/encrypt`、`POST /api/rsa/decrypt` |
| RSA 签名验签 | `POST /api/rsa/sign`、`POST /api/rsa/verify` |
| ECC 参数与密钥生成 | `GET /api/ecc/parameters`、`POST /api/ecc/generate` |
| ECDSA 密钥、签名与验签 | `POST /api/ecdsa/generate`、`POST /api/ecdsa/sign`、`POST /api/ecdsa/verify` |

## 测试与校验

运行自动化测试：

```bash
python -m pytest
```

当前结果：

```text
26 passed
```

运行标准向量与一致性校验：

```bash
python -m scripts.verify_test_vectors
```

当前结果：

```text
10/10 checks passed
```

## 批量基准测试

运行 benchmark 脚本：

```bash
python scripts/batch_benchmark.py
```

输出文件：

- 原始记录：`report/tables/benchmark/benchmark_raw_results.csv`
- 汇总结果：`report/tables/benchmark/benchmark_summary.csv`
- 可视化图表：`report/images/benchmark/`

## 报告材料

项目包含完整的 LaTeX 论文源码和实验图表材料：

- 论文主文件：`report/main.tex`
- 参考文献：`report/references.bib`
- 系统架构图：`report/images/`
- 基准测试数据：`report/tables/benchmark/`
- 生成版 PDF：`report/main.pdf`

使用 XeLaTeX 编译：

```bash
latexmk -xelatex -interaction=nonstopmode -halt-on-error report/main.tex
```

## 项目结构

```text
crypto_midterm_project/
├── app/
│   ├── api/              # FastAPI 路由
│   ├── crypto_core/      # 密码算法核心实现与封装
│   ├── schemas/          # 请求与响应模型
│   └── utils/            # 响应、编码、填充和异常处理工具
├── demo/                 # 示例输入和 curl 调用命令
├── docs/                 # 系统设计、接口设计和测试说明
├── report/               # LaTeX 报告、图表和基准测试数据
├── scripts/              # 基准测试与标准向量校验脚本
├── tests/                # pytest 测试用例
├── requirements.txt
└── run.py
```

## 安全边界说明

CipherForge Lab 面向受控实验、接口验证和论文分析，不是生产级密码服务，也不能替代经过审计的安全库。

项目中包含 RSA-1024、SHA1、160 位椭圆曲线等算法或参数，主要用于算法覆盖、兼容性说明和实验分析，不应作为生产环境默认安全配置。
