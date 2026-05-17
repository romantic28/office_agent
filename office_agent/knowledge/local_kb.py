from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from office_agent.config.settings import KnowledgeBaseConfig, load_settings
from office_agent.tools.document_processing import read_document
from office_agent.tools.safe_paths import ensure_existing_path, relative_to_workspace, resolve_safe_path


DEFAULT_HF_ENDPOINT = "https://hf-mirror.com"


@dataclass(frozen=True)
class DocumentChunk:
    id: str
    text: str
    metadata: dict[str, str | int]


class LocalKnowledgeBase:
    def __init__(self, config: KnowledgeBaseConfig | None = None) -> None:
        self.config = config or load_settings().knowledge_base
        self.persist_directory = resolve_safe_path(self.config.persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        self._client = None
        self._collection = None
        self._embedding_model = None

    @property
    def collection(self):
        if self._collection is None:
            import chromadb

            self._client = chromadb.PersistentClient(path=str(self.persist_directory))
            self._collection = self._client.get_or_create_collection(
                name=self.config.collection_name,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    def _ensure_huggingface_mirror(self) -> None:
        project_root = Path(__file__).resolve().parents[2]
        load_dotenv(project_root / ".env", override=False)
        endpoint = os.getenv("HF_ENDPOINT", DEFAULT_HF_ENDPOINT) or DEFAULT_HF_ENDPOINT
        os.environ["HF_ENDPOINT"] = endpoint

        try:
            import huggingface_hub.constants as hf_constants

            hf_constants.ENDPOINT = endpoint.rstrip("/")
        except Exception:
            pass

    def _get_embedding_model(self):
        if self._embedding_model is None:
            self._ensure_huggingface_mirror()
            from sentence_transformers import SentenceTransformer

            self._embedding_model = SentenceTransformer(self.config.embedding_model)
        return self._embedding_model

    def _embed(self, texts: list[str]) -> list[list[float]]:
        model = self._get_embedding_model()
        embeddings = model.encode(texts, normalize_embeddings=True)
        return embeddings.tolist()

    def _chunk_text(self, text: str, source: str) -> list[DocumentChunk]:
        chunk_size = max(100, self.config.chunk_size)
        overlap = min(max(0, self.config.chunk_overlap), chunk_size - 1)
        chunks: list[DocumentChunk] = []
        start = 0
        index = 0

        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk_text = text[start:end].strip()
            if chunk_text:
                digest = hashlib.sha1(f"{source}:{index}:{chunk_text}".encode("utf-8")).hexdigest()
                chunks.append(
                    DocumentChunk(
                        id=digest,
                        text=chunk_text,
                        metadata={"source": source, "chunk_index": index},
                    )
                )
            if end >= len(text):
                break
            start = end - overlap
            index += 1

        return chunks

    def _iter_files(self, path: Path) -> list[Path]:
        supported = {".txt", ".md", ".csv", ".json", ".yaml", ".yml", ".docx", ".pdf", ".xlsx", ".xls"}
        if path.is_file():
            return [path] if path.suffix.lower() in supported else []
        return [item for item in path.rglob("*") if item.is_file() and item.suffix.lower() in supported]

    def ingest_path(self, path: str) -> dict[str, int | str]:
        resolved = ensure_existing_path(path)
        files = self._iter_files(resolved)
        if not files:
            return {"files": 0, "chunks": 0, "message": "没有找到可导入的文档。"}

        total_chunks = 0
        failed: list[str] = []

        for file in files:
            content = read_document.invoke({"file_path": str(file)})
            if content.startswith("读取文档失败") or content.startswith("暂不支持") or not content.strip():
                failed.append(relative_to_workspace(file))
                continue

            source = relative_to_workspace(file)
            chunks = self._chunk_text(content, source)
            if not chunks:
                continue

            self.collection.upsert(
                ids=[chunk.id for chunk in chunks],
                documents=[chunk.text for chunk in chunks],
                embeddings=self._embed([chunk.text for chunk in chunks]),
                metadatas=[chunk.metadata for chunk in chunks],
            )
            total_chunks += len(chunks)

        message = f"已导入 {len(files) - len(failed)} 个文件，{total_chunks} 个文本块。"
        if failed:
            message += f" 导入失败：{', '.join(failed[:10])}"
        return {"files": len(files) - len(failed), "chunks": total_chunks, "message": message}

    def query(self, question: str, top_k: int | None = None) -> str:
        if not question.strip():
            return "请输入知识库问题。"

        count = self.collection.count()
        if count == 0:
            return "知识库为空，请先使用 ingest_knowledge 导入文档。"

        limit = top_k or self.config.top_k
        result = self.collection.query(
            query_embeddings=self._embed([question]),
            n_results=limit,
            include=["documents", "metadatas", "distances"],
        )

        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        if not documents:
            return "没有检索到相关知识。"

        lines = ["以下是从本地知识库检索到的相关内容，请基于这些内容回答用户问题："]
        for index, document in enumerate(documents, start=1):
            metadata = metadatas[index - 1] if index - 1 < len(metadatas) else {}
            distance = distances[index - 1] if index - 1 < len(distances) else None
            source = metadata.get("source", "未知来源") if isinstance(metadata, dict) else "未知来源"
            score_text = f"，距离：{distance:.4f}" if isinstance(distance, float) else ""
            lines.append(f"\n[{index}] 来源：{source}{score_text}\n{document}")
        return "\n".join(lines)

    def stats(self) -> str:
        return f"知识库路径：{relative_to_workspace(self.persist_directory)}\n集合：{self.config.collection_name}\n文本块数量：{self.collection.count()}"
