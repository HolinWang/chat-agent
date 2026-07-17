from __future__ import annotations

import os
import httpx

EMBEDDING_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
EMBEDDING_MODEL = "text-embedding-v3"
MAX_BATCH_SIZE = 10
REQUEST_TIMEOUT = 30.0


def embed_text(text: str) -> list[float]:
    """将单段文本向量化，返回 embedding 向量。"""
    api_key = os.environ.get("ALI_AI_API_KEY")
    if not api_key:
        raise RuntimeError("ALI_AI_API_KEY 未设置")

    payload = {
        "model": EMBEDDING_MODEL,
        "input": text,
    }

    with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
        resp = client.post(
            f"{EMBEDDING_BASE_URL}/embeddings",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["data"][0]["embedding"]


def embed_texts(texts: list[str]) -> list[list[float]]:
    """批量向量化，自动分批（DashScope 单次最多 10 条）。"""
    api_key = os.environ.get("ALI_AI_API_KEY")
    if not api_key:
        raise RuntimeError("ALI_AI_API_KEY 未设置")

    all_vectors: list[list[float]] = []

    for i in range(0, len(texts), MAX_BATCH_SIZE):
        batch = texts[i : i + MAX_BATCH_SIZE]
        payload = {
            "model": EMBEDDING_MODEL,
            "input": batch,
        }

        with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
            resp = client.post(
                f"{EMBEDDING_BASE_URL}/embeddings",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()
            all_vectors.extend(item["embedding"] for item in data["data"])

    return all_vectors
