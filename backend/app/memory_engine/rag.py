from pathlib import Path
from typing import Any

from app.core.config import settings
from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode
from app.database.sqlite import db
from app.document_processor.service import extract_document_sections
from app.security.path_guard import validate_authorized_path

INDEXABLE_SUFFIXES = {".pdf", ".docx", ".txt", ".md", ".csv", ".xlsx"}


def _chunk_text(text: str, chunk_size: int = 1000, overlap: int = 150) -> list[str]:
    if not text:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = max(0, end - overlap)
    return chunks


class KnowledgeBaseEngine:
    """Local RAG index backed by Sentence Transformers + ChromaDB + SQLite metadata."""

    def __init__(self) -> None:
        self._client: Any = None
        self._embedder: Any = None

    def _get_embedder(self) -> Any:
        if self._embedder is None:
            try:
                from sentence_transformers import SentenceTransformer

                self._embedder = SentenceTransformer("all-MiniLM-L6-v2")
            except Exception as exc:
                raise EpinoAppException(
                    EpinoError(
                        code=EpinoErrorCode.EMBEDDING_GENERATION_FAILED,
                        user_message="Local Sentence Transformers embedding model could not be loaded.",
                        remediation=f"Ensure 'sentence-transformers' and local model cache are available: {exc}",
                        retryable=True,
                    ),
                    status_code=503,
                ) from exc
        return self._embedder

    def _get_collection(self) -> Any:
        if self._client is None:
            try:
                import chromadb

                settings.chroma_dir.mkdir(parents=True, exist_ok=True)
                self._client = chromadb.PersistentClient(path=str(settings.chroma_dir))
            except Exception as exc:
                raise EpinoAppException(
                    EpinoError(
                        code=EpinoErrorCode.DATABASE_CONNECTION_FAILED,
                        user_message="Failed to initialize local ChromaDB vector store.",
                        remediation=str(exc),
                        retryable=True,
                    ),
                    status_code=500,
                ) from exc
        return self._client.get_or_create_collection(name="epino_knowledge_base")

    def index_folder(self, folder_path: str) -> dict[str, Any]:
        root = validate_authorized_path(folder_path, require_write=False)
        collection = self._get_collection()
        embedder = self._get_embedder()

        indexed_files = 0
        total_chunks = 0
        for file_path in root.rglob("*"):
            if not file_path.is_file() or file_path.suffix.lower() not in INDEXABLE_SUFFIXES:
                continue
            mtime = file_path.stat().st_mtime
            prev_mtime = db.get_index_file_mtime(str(file_path))
            if prev_mtime is not None and abs(prev_mtime - mtime) < 1e-6:
                indexed_files += 1
                continue

            sections = extract_document_sections(str(file_path))
            doc_ids: list[str] = []
            docs: list[str] = []
            metas: list[dict[str, str]] = []
            for s_idx, sec in enumerate(sections):
                for c_idx, chunk in enumerate(_chunk_text(sec["text"])):
                    doc_ids.append(f"{file_path}::{s_idx}::{c_idx}")
                    docs.append(chunk)
                    metas.append(
                        {
                            "folder_path": str(root),
                            "file_path": str(file_path),
                            "location": sec["location"],
                        }
                    )
            if docs:
                embeddings = embedder.encode(docs).tolist()
                collection.upsert(
                    ids=doc_ids, documents=docs, embeddings=embeddings, metadatas=metas
                )
                db.upsert_index_file(str(file_path), str(root), mtime, len(docs))
                total_chunks += len(docs)
            indexed_files += 1

        db.mark_folder_indexed(str(root), True, indexed_files)
        return {"folder_path": str(root), "indexed_files": indexed_files, "new_chunks": total_chunks}

    def remove_folder_index(self, folder_path: str) -> None:
        resolved = str(Path(folder_path).resolve(strict=False))
        collection = self._get_collection()
        collection.delete(where={"folder_path": resolved})
        db.mark_folder_indexed(resolved, False, 0)

    def search(self, query: str, folder_path: str | None = None, top_k: int = 5) -> list[dict[str, Any]]:
        if folder_path:
            validate_authorized_path(folder_path, require_write=False)
        collection = self._get_collection()
        embedder = self._get_embedder()
        q_emb = embedder.encode([query]).tolist()
        where = {"folder_path": str(Path(folder_path).resolve())} if folder_path else None
        res = collection.query(query_embeddings=q_emb, n_results=top_k, where=where)
        docs = res.get("documents", [[]])[0]
        metas = res.get("metadatas", [[]])[0]
        dists = res.get("distances", [[]])[0]
        hits: list[dict[str, Any]] = []
        for doc, meta, dist in zip(docs, metas, dists):
            hits.append(
                {
                    "document_path": meta.get("file_path", ""),
                    "location": meta.get("location", "chunk"),
                    "score": round(max(0.0, 1.0 - float(dist)), 4),
                    "excerpt": doc,
                }
            )
        return hits


knowledge_base = KnowledgeBaseEngine()
