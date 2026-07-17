from __future__ import annotations

import math


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """纯 Python 余弦相似度计算。"""
    if len(a) != len(b):
        raise ValueError("向量维度不一致")
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


class VectorStore:
    """内存向量存储，支持相似度检索。"""

    def __init__(self):
        self.documents: list[dict] = []
        self.vectors: list[list[float]] = []

    def add(self, document: dict, vector: list[float]) -> None:
        """添加文档及其向量。"""
        self.documents.append(document)
        self.vectors.append(vector)

    def search(self, query_vector: list[float], top_k: int = 5) -> list[dict]:
        """根据查询向量返回最相似的 top_k 个文档（含相似度）。"""
        if not self.vectors:
            return []

        scored = [
            (cosine_similarity(query_vector, vec), doc)
            for vec, doc in zip(self.vectors, self.documents)
        ]
        scored.sort(key=lambda pair: pair[0], reverse=True)

        results = []
        for score, doc in scored[:top_k]:
            results.append({**doc, "score": round(score, 4)})
        return results

    def is_loaded(self) -> bool:
        return len(self.vectors) > 0
