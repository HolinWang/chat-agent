from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import ClassVar

from ..core.embedding import embed_text

# 保留原有的 PolicyDoc 以向后兼容
@dataclass
class PolicyDoc:
    title: str
    content: str
    score: float = 0.0
    category: str = ""
    keywords: list[str] | None = None


class SemanticRAG:
    """基于向量检索的知识库 RAG，延迟初始化 embedding 向量。"""

    _instance: ClassVar[SemanticRAG | None] = None
    _initialized: ClassVar[bool] = False

    def __new__(cls) -> SemanticRAG:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._store = None
        return cls._instance

    def _lazy_init(self) -> None:
        if self._initialized:
            return

        from .vector_store import VectorStore

        self._store = VectorStore()

        kb_path = os.path.join(os.path.dirname(__file__), "knowledge_base.json")
        try:
            with open(kb_path, "r", encoding="utf-8") as f:
                docs = json.load(f)
        except FileNotFoundError:
            print("[RAG] knowledge_base.json 未找到，知识库为空。")
            self._initialized = True
            return

        # 批量 embedding
        texts = [doc["content"] for doc in docs]
        print(f"[RAG] 正在向量化 {len(texts)} 篇文档...")
        try:
            from ..core.embedding import embed_texts

            vectors = embed_texts(texts)
        except Exception as e:
            print(f"[RAG] embedding 失败: {e}，使用空向量集。")
            vectors = [[] for _ in texts]

        for doc, vec in zip(docs, vectors):
            self._store.add(doc, vec)

        print(f"[RAG] 知识库初始化完成，共 {len(docs)} 篇文档。")
        self._initialized = True

    def search(self, query: str, top_k: int = 5) -> list[PolicyDoc]:
        """语义检索，返回相关度最高的 top_k 篇文档。"""
        self._lazy_init()

        if not self._store or not self._store.is_loaded():
            return self._fallback_search(query, top_k)

        try:
            query_vec = embed_text(query)
            results = self._store.search(query_vec, top_k)
        except Exception as e:
            print(f"[RAG] 语义检索失败，回退关键词匹配: {e}")
            return self._fallback_search(query, top_k)

        return [
            PolicyDoc(
                title=r.get("title", ""),
                content=r.get("content", ""),
                score=r.get("score", 0.0),
                category=r.get("category", ""),
                keywords=r.get("keywords"),
            )
            for r in results
            if r.get("score", 0) > 0.0
        ] or self._fallback_search(query, top_k)

    def _fallback_search(self, query: str, top_k: int = 3) -> list[PolicyDoc]:
        """关键词兜底匹配，在 embedding 不可用时使用。"""
        kb_path = os.path.join(os.path.dirname(__file__), "knowledge_base.json")
        try:
            with open(kb_path, "r", encoding="utf-8") as f:
                docs: list[dict] = json.load(f)
        except FileNotFoundError:
            return []

        scored = []
        for doc in docs:
            score = 0
            text = f"{doc['title']} {doc['content']}"
            for kw in doc.get("keywords", []):
                if kw in query:
                    score += 2
            scored.append((score, doc))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [
            PolicyDoc(title=d["title"], content=d["content"], score=float(s), category=d.get("category", ""))
            for s, d in scored[:top_k] if s > 0
        ] or [
            PolicyDoc(title=docs[0]["title"], content=docs[0]["content"], score=0.0, category=docs[0].get("category", ""))
        ]


# 全局单例
_rag_instance: SemanticRAG | None = None


def get_rag() -> SemanticRAG:
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = SemanticRAG()
    return _rag_instance


def search_policy(query: str, top_k: int = 5) -> list[PolicyDoc]:
    """兼容旧接口：按查询返回语义相关文档列表。"""
    return get_rag().search(query, top_k)
