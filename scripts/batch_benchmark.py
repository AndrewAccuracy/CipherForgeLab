import argparse
import csv
import math
import os
import statistics
import sys
import time
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(PROJECT_ROOT / ".matplotlib"))
Path(os.environ["MPLCONFIGDIR"]).mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
matplotlib.rcParams["font.sans-serif"] = ["Songti SC", "PingFang HK", "Heiti TC", "Arial Unicode MS"]
matplotlib.rcParams["axes.unicode_minus"] = False
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)

TEXT_SIZES = [16, 64, 256, 1024]
RSA_SIZES = [16, 64]
REPEAT_DEFAULT = 8
WARMUP_DEFAULT = 3


def ascii_text(size: int) -> str:
    pattern = "crypto-benchmark-"
    repeats = math.ceil(size / len(pattern))
    return (pattern * repeats)[:size]


def utf8_sample() -> str:
    return "网络信息安全实验平台"


def ensure_dirs(base: Path) -> tuple[Path, Path]:
    csv_dir = base / "tables" / "benchmark"
    img_dir = base / "images" / "benchmark"
    csv_dir.mkdir(parents=True, exist_ok=True)
    img_dir.mkdir(parents=True, exist_ok=True)
    return csv_dir, img_dir


def base64_encoded(size: int) -> str:
    payload = {"text": ascii_text(size)}
    response = client.post("/api/encoding/base64/encode", json=payload).json()
    return response["data"]["output"]


def utf8_hex() -> str:
    response = client.post("/api/encoding/utf8/encode", json={"text": utf8_sample()}).json()
    return response["data"]["hex"]


def aes_ciphertext(size: int) -> str:
    response = client.post(
        "/api/symmetric/aes/encrypt",
        json={"text": ascii_text(size), "key": "1234567890abcdef", "iv": "abcdef1234567890"},
    ).json()
    return response["data"]["ciphertext"]


def sm4_ciphertext(size: int) -> str:
    response = client.post(
        "/api/symmetric/sm4/encrypt",
        json={"text": ascii_text(size), "key": "1234567890abcdef", "iv": "abcdef1234567890"},
    ).json()
    return response["data"]["ciphertext"]


def rc6_ciphertext(size: int) -> str:
    response = client.post(
        "/api/symmetric/rc6/encrypt",
        json={"text": ascii_text(size), "key": "1234567890abcdef", "iv": "abcdef1234567890"},
    ).json()
    return response["data"]["ciphertext"]


def rsa_context() -> dict:
    keys = client.post("/api/rsa/generate").json()["data"]
    plaintext = ascii_text(64)
    ciphertext = client.post(
        "/api/rsa/encrypt",
        json={"plaintext": plaintext, "public_key_pem": keys["public_key_pem"]},
    ).json()["data"]["ciphertext"]
    signature = client.post(
        "/api/rsa/sign",
        json={"message": plaintext, "private_key_pem": keys["private_key_pem"]},
    ).json()["data"]["signature"]
    return {
        "public_key_pem": keys["public_key_pem"],
        "private_key_pem": keys["private_key_pem"],
        "ciphertext": ciphertext,
        "signature": signature,
        "message": plaintext,
    }


def ecdsa_context() -> dict:
    keys = client.post("/api/ecdsa/generate").json()["data"]
    message = ascii_text(256)
    signature = client.post(
        "/api/ecdsa/sign",
        json={"message": message, "private_key_hex": keys["private_key_hex"]},
    ).json()["data"]["signature"]
    return {
        "private_key_hex": keys["private_key_hex"],
        "public_key": keys["public_key"],
        "signature": signature,
        "message": message,
    }


def endpoint_specs() -> list[dict]:
    rsa = rsa_context()
    ecdsa = ecdsa_context()
    utf8_hex_value = utf8_hex()
    specs = [
        {
            "family": "platform",
            "name": "root",
            "method": "GET",
            "path": "/",
            "sizes": [0],
            "payload_builder": lambda size: None,
        },
        {
            "family": "encoding",
            "name": "base64_encode",
            "method": "POST",
            "path": "/api/encoding/base64/encode",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"text": ascii_text(size)},
        },
        {
            "family": "encoding",
            "name": "base64_decode",
            "method": "POST",
            "path": "/api/encoding/base64/decode",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"text": base64_encoded(size)},
        },
        {
            "family": "encoding",
            "name": "utf8_encode",
            "method": "POST",
            "path": "/api/encoding/utf8/encode",
            "sizes": [len(utf8_sample().encode("utf-8"))],
            "payload_builder": lambda size: {"text": utf8_sample()},
        },
        {
            "family": "encoding",
            "name": "utf8_decode",
            "method": "POST",
            "path": "/api/encoding/utf8/decode",
            "sizes": [len(bytes.fromhex(utf8_hex_value))],
            "payload_builder": lambda size: {"text": utf8_hex_value},
        },
        {
            "family": "hash",
            "name": "sha1",
            "method": "POST",
            "path": "/api/hash/sha1",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"text": ascii_text(size)},
        },
        {
            "family": "hash",
            "name": "sha256",
            "method": "POST",
            "path": "/api/hash/sha256",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"text": ascii_text(size)},
        },
        {
            "family": "hash",
            "name": "sha3",
            "method": "POST",
            "path": "/api/hash/sha3",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"text": ascii_text(size)},
        },
        {
            "family": "hash",
            "name": "ripemd160",
            "method": "POST",
            "path": "/api/hash/ripemd160",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"text": ascii_text(size)},
        },
        {
            "family": "mac",
            "name": "hmac_sha1",
            "method": "POST",
            "path": "/api/mac/hmac-sha1",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"text": ascii_text(size), "key": "secret-key"},
        },
        {
            "family": "mac",
            "name": "hmac_sha256",
            "method": "POST",
            "path": "/api/mac/hmac-sha256",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"text": ascii_text(size), "key": "secret-key"},
        },
        {
            "family": "kdf",
            "name": "pbkdf2",
            "method": "POST",
            "path": "/api/kdf/pbkdf2",
            "sizes": [32],
            "payload_builder": lambda size: {"password": "password", "salt": "salt", "iterations": 10000, "dklen": size},
        },
        {
            "family": "symmetric",
            "name": "aes_encrypt",
            "method": "POST",
            "path": "/api/symmetric/aes/encrypt",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"text": ascii_text(size), "key": "1234567890abcdef", "iv": "abcdef1234567890"},
        },
        {
            "family": "symmetric",
            "name": "aes_decrypt",
            "method": "POST",
            "path": "/api/symmetric/aes/decrypt",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"ciphertext": aes_ciphertext(size), "key": "1234567890abcdef", "iv": "abcdef1234567890"},
        },
        {
            "family": "symmetric",
            "name": "sm4_encrypt",
            "method": "POST",
            "path": "/api/symmetric/sm4/encrypt",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"text": ascii_text(size), "key": "1234567890abcdef", "iv": "abcdef1234567890"},
        },
        {
            "family": "symmetric",
            "name": "sm4_decrypt",
            "method": "POST",
            "path": "/api/symmetric/sm4/decrypt",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"ciphertext": sm4_ciphertext(size), "key": "1234567890abcdef", "iv": "abcdef1234567890"},
        },
        {
            "family": "symmetric",
            "name": "rc6_encrypt",
            "method": "POST",
            "path": "/api/symmetric/rc6/encrypt",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"text": ascii_text(size), "key": "1234567890abcdef", "iv": "abcdef1234567890"},
        },
        {
            "family": "symmetric",
            "name": "rc6_decrypt",
            "method": "POST",
            "path": "/api/symmetric/rc6/decrypt",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"ciphertext": rc6_ciphertext(size), "key": "1234567890abcdef", "iv": "abcdef1234567890"},
        },
        {
            "family": "rsa",
            "name": "rsa_generate",
            "method": "POST",
            "path": "/api/rsa/generate",
            "sizes": [1024],
            "payload_builder": lambda size: None,
        },
        {
            "family": "rsa",
            "name": "rsa_encrypt",
            "method": "POST",
            "path": "/api/rsa/encrypt",
            "sizes": RSA_SIZES,
            "payload_builder": lambda size: {"plaintext": ascii_text(size), "public_key_pem": rsa["public_key_pem"]},
        },
        {
            "family": "rsa",
            "name": "rsa_decrypt",
            "method": "POST",
            "path": "/api/rsa/decrypt",
            "sizes": [64],
            "payload_builder": lambda size: {"ciphertext": rsa["ciphertext"], "private_key_pem": rsa["private_key_pem"]},
        },
        {
            "family": "rsa",
            "name": "rsa_sign",
            "method": "POST",
            "path": "/api/rsa/sign",
            "sizes": RSA_SIZES,
            "payload_builder": lambda size: {"message": ascii_text(size), "private_key_pem": rsa["private_key_pem"]},
        },
        {
            "family": "rsa",
            "name": "rsa_verify",
            "method": "POST",
            "path": "/api/rsa/verify",
            "sizes": [64],
            "payload_builder": lambda size: {"message": rsa["message"], "signature": rsa["signature"], "public_key_pem": rsa["public_key_pem"]},
        },
        {
            "family": "ecc",
            "name": "ecc_generate",
            "method": "POST",
            "path": "/api/ecc/generate",
            "sizes": [160],
            "payload_builder": lambda size: None,
        },
        {
            "family": "ecc",
            "name": "ecc_parameters",
            "method": "GET",
            "path": "/api/ecc/parameters",
            "sizes": [160],
            "payload_builder": lambda size: None,
        },
        {
            "family": "ecdsa",
            "name": "ecdsa_generate",
            "method": "POST",
            "path": "/api/ecdsa/generate",
            "sizes": [160],
            "payload_builder": lambda size: None,
        },
        {
            "family": "ecdsa",
            "name": "ecdsa_sign",
            "method": "POST",
            "path": "/api/ecdsa/sign",
            "sizes": TEXT_SIZES,
            "payload_builder": lambda size: {"message": ascii_text(size), "private_key_hex": ecdsa["private_key_hex"]},
        },
        {
            "family": "ecdsa",
            "name": "ecdsa_verify",
            "method": "POST",
            "path": "/api/ecdsa/verify",
            "sizes": [256],
            "payload_builder": lambda size: {"message": ecdsa["message"], "signature": ecdsa["signature"], "public_key": ecdsa["public_key"]},
        },
    ]
    return specs


def invoke(method: str, path: str, payload: Optional[dict]):
    if method == "GET":
        return client.get(path)
    return client.post(path, json=payload)


def benchmark(specs: list[dict], repeat: int, warmup: int) -> list[dict]:
    records = []
    for spec in specs:
        for size in spec["sizes"]:
            payload = spec["payload_builder"](size)
            for _ in range(warmup):
                invoke(spec["method"], spec["path"], payload)
            for run_idx in range(1, repeat + 1):
                started = time.perf_counter()
                response = invoke(spec["method"], spec["path"], payload)
                elapsed_ms = (time.perf_counter() - started) * 1000
                body = response.json()
                records.append(
                    {
                        "family": spec["family"],
                        "endpoint_name": spec["name"],
                        "method": spec["method"],
                        "path": spec["path"],
                        "payload_size": size,
                        "run_index": run_idx,
                        "latency_ms": round(elapsed_ms, 4),
                        "http_status": response.status_code,
                        "service_code": body.get("code"),
                        "success": 1 if response.status_code == 200 and body.get("code") == 200 else 0,
                    }
                )
    return records


def write_csv(path: Path, rows: list[dict], headers: list[str]):
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def summarize(records: list[dict]) -> list[dict]:
    grouped = {}
    for row in records:
        key = (row["family"], row["endpoint_name"], row["method"], row["path"], row["payload_size"])
        grouped.setdefault(key, []).append(row)

    summary_rows = []
    for key, rows in grouped.items():
        latencies = [row["latency_ms"] for row in rows]
        success_rate = sum(row["success"] for row in rows) / len(rows)
        summary_rows.append(
            {
                "family": key[0],
                "endpoint_name": key[1],
                "method": key[2],
                "path": key[3],
                "payload_size": key[4],
                "runs": len(rows),
                "avg_latency_ms": round(statistics.mean(latencies), 4),
                "min_latency_ms": round(min(latencies), 4),
                "max_latency_ms": round(max(latencies), 4),
                "stdev_latency_ms": round(statistics.pstdev(latencies), 4),
                "success_rate": round(success_rate, 4),
            }
        )
    return sorted(summary_rows, key=lambda item: (item["family"], item["endpoint_name"], item["payload_size"]))


def plot_avg_latency(summary_rows: list[dict], output: Path):
    rows = sorted(summary_rows, key=lambda item: item["avg_latency_ms"], reverse=True)
    labels = [row["endpoint_name"] for row in rows]
    values = [row["avg_latency_ms"] for row in rows]
    plt.figure(figsize=(14, 10))
    plt.barh(labels, values, color="#2d6df6")
    plt.xlabel("平均延迟 (ms)")
    plt.ylabel("接口")
    plt.title("各接口平均延迟对比")
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.savefig(output, dpi=180)
    plt.close()


def plot_scaling(summary_rows: list[dict], output: Path):
    selected = {"sha256", "aes_encrypt", "sm4_encrypt", "rc6_encrypt", "ecdsa_sign"}
    plt.figure(figsize=(11, 6))
    for endpoint in selected:
        rows = [row for row in summary_rows if row["endpoint_name"] == endpoint and row["payload_size"] > 0]
        rows.sort(key=lambda item: item["payload_size"])
        if rows:
            plt.plot(
                [row["payload_size"] for row in rows],
                [row["avg_latency_ms"] for row in rows],
                marker="o",
                linewidth=2,
                label=endpoint,
            )
    plt.xlabel("输入规模 (字节)")
    plt.ylabel("平均延迟 (ms)")
    plt.title("代表性算法延迟随输入规模变化")
    plt.legend()
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(output, dpi=180)
    plt.close()


def plot_success(summary_rows: list[dict], output: Path):
    rows = sorted(summary_rows, key=lambda item: (item["success_rate"], item["endpoint_name"]))
    labels = [row["endpoint_name"] for row in rows]
    values = [row["success_rate"] * 100 for row in rows]
    plt.figure(figsize=(14, 10))
    plt.barh(labels, values, color="#27ae60")
    plt.xlabel("成功率 (%)")
    plt.ylabel("接口")
    plt.title("各接口成功率统计")
    plt.xlim(0, 105)
    plt.tight_layout()
    plt.savefig(output, dpi=180)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description="Batch benchmark for the crypto FastAPI project.")
    parser.add_argument("--repeat", type=int, default=REPEAT_DEFAULT, help="Measured runs per case.")
    parser.add_argument("--warmup", type=int, default=WARMUP_DEFAULT, help="Warmup runs per case.")
    parser.add_argument(
        "--output-base",
        default="report",
        help="Base directory that contains tables/ and images/ subdirectories.",
    )
    args = parser.parse_args()

    output_base = Path(args.output_base)
    csv_dir, img_dir = ensure_dirs(output_base)

    specs = endpoint_specs()
    records = benchmark(specs, repeat=args.repeat, warmup=args.warmup)
    summary = summarize(records)

    raw_csv = csv_dir / "benchmark_raw_results.csv"
    summary_csv = csv_dir / "benchmark_summary.csv"
    write_csv(
        raw_csv,
        records,
        ["family", "endpoint_name", "method", "path", "payload_size", "run_index", "latency_ms", "http_status", "service_code", "success"],
    )
    write_csv(
        summary_csv,
        summary,
        ["family", "endpoint_name", "method", "path", "payload_size", "runs", "avg_latency_ms", "min_latency_ms", "max_latency_ms", "stdev_latency_ms", "success_rate"],
    )

    plot_avg_latency(summary, img_dir / "benchmark_avg_latency_by_endpoint.png")
    plot_scaling(summary, img_dir / "benchmark_latency_scaling.png")
    plot_success(summary, img_dir / "benchmark_success_rate.png")

    print(f"Benchmark completed. Raw CSV: {raw_csv}")
    print(f"Benchmark completed. Summary CSV: {summary_csv}")
    print(f"Charts saved in: {img_dir}")


if __name__ == "__main__":
    main()
