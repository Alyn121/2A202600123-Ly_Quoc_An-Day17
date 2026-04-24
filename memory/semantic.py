"""
Semantic Memory - ChromaDB Vector Store

Lưu trữ và truy xuất thông tin semantic (FAQ, knowledge base) 
sử dụng ChromaDB in-memory vector store.
Tự động tải embedding model với timeout dài và retry.
"""

import json
import os
import tarfile
import time
import urllib.request
from pathlib import Path
from typing import Optional

import chromadb


def _ensure_onnx_model(max_retries: int = 3, timeout: int = 300) -> None:
    """
    Pre-download ChromaDB's default ONNX embedding model nếu chưa có.
    Dùng timeout dài (300s) và retry (3 lần) để tránh lỗi timeout.

    Model: all-MiniLM-L6-v2 (~79MB)
    Cache: ~/.cache/chroma/onnx_models/all-MiniLM-L6-v2/
    """
    cache_dir = Path.home() / ".cache" / "chroma" / "onnx_models" / "all-MiniLM-L6-v2"
    model_file = cache_dir / "onnx" / "model.onnx"

    # Nếu model đã có → skip
    if model_file.exists():
        return

    tar_path = cache_dir / "onnx.tar.gz"
    url = "https://chroma-onnx-models.s3.amazonaws.com/all-MiniLM-L6-v2/onnx.tar.gz"

    cache_dir.mkdir(parents=True, exist_ok=True)

    for attempt in range(1, max_retries + 1):
        try:
            print(f"[INFO] Đang tải embedding model (lần {attempt}/{max_retries})...")
            print(f"[INFO] File: all-MiniLM-L6-v2 (~79MB)")
            print(f"[INFO] Timeout: {timeout}s. Vui lòng đợi...")

            # Tải với timeout dài + chunked download + progress
            req = urllib.request.Request(url)
            response = urllib.request.urlopen(req, timeout=timeout)
            total_size = int(response.headers.get('Content-Length', 0))

            downloaded = 0
            chunk_size = 1024 * 256  # 256KB chunks

            with open(str(tar_path), "wb") as f:
                while True:
                    chunk = response.read(chunk_size)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        pct = downloaded * 100 // total_size
                        mb_done = downloaded / (1024 * 1024)
                        mb_total = total_size / (1024 * 1024)
                        print(f"\r[INFO] Đã tải: {mb_done:.1f}/{mb_total:.1f} MB ({pct}%)", end="", flush=True)

            print()  # Newline sau progress

            # Giải nén
            print("[INFO] Đang giải nén model...")
            with tarfile.open(str(tar_path), "r:gz") as tar:
                tar.extractall(path=str(cache_dir))

            # Xóa file tar.gz sau khi giải nén
            if tar_path.exists():
                tar_path.unlink()

            print("[INFO] ✅ Tải embedding model thành công!")
            return

        except Exception as e:
            print(f"[WARN] Lần {attempt} thất bại: {e}")
            # Xóa file tải dở nếu có
            if tar_path.exists():
                try:
                    tar_path.unlink()
                except OSError:
                    pass

            if attempt < max_retries:
                wait = 5 * attempt
                print(f"[INFO] Đợi {wait}s rồi thử lại...")
                time.sleep(wait)
            else:
                print("[ERROR] Không thể tải model sau nhiều lần thử.")
                print("[INFO] Bạn có thể tải thủ công:")
                print(f"  1. Tải: {url}")
                print(f"  2. Giải nén vào: {cache_dir}")
                raise RuntimeError(
                    f"Không thể tải embedding model sau {max_retries} lần thử. "
                    f"Kiểm tra kết nối mạng hoặc tải thủ công."
                ) from e


class SemanticMemory:
    """Semantic memory dùng ChromaDB để lưu và tìm kiếm vector."""

    def __init__(self, collection_name: str = "knowledge_base"):
        """
        Khởi tạo semantic memory với ChromaDB.
        Tự động tải embedding model nếu chưa có (timeout 300s, retry 3 lần).

        Args:
            collection_name: Tên collection trong ChromaDB.
        """
        # Pre-download model trước khi ChromaDB cần
        _ensure_onnx_model(max_retries=3, timeout=300)

        self._client = chromadb.Client()
        self._collection = self._client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        self._doc_count = 0

    def add_document(self, text: str, metadata: Optional[dict] = None) -> str:
        """
        Thêm một document vào vector store.

        Args:
            text: Nội dung document
            metadata: Metadata đi kèm (optional)

        Returns:
            ID của document vừa thêm.
        """
        self._doc_count += 1
        doc_id = f"doc_{self._doc_count}"
        self._collection.add(
            documents=[text],
            metadatas=[metadata or {}],
            ids=[doc_id],
        )
        return doc_id

    def search(self, query: str, n_results: int = 3) -> list[dict]:
        """
        Tìm kiếm documents tương tự với query.

        Args:
            query: Câu truy vấn
            n_results: Số kết quả trả về

        Returns:
            List các dict chứa document, metadata, distance.
        """
        if self._collection.count() == 0:
            return []

        # Đảm bảo n_results không vượt quá số documents
        actual_n = min(n_results, self._collection.count())
        results = self._collection.query(
            query_texts=[query],
            n_results=actual_n,
        )

        formatted_results = []
        if results and results["documents"]:
            for i, doc in enumerate(results["documents"][0]):
                formatted_results.append({
                    "document": doc,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else 0,
                })
        return formatted_results

    def load_faq(self, filepath: str = "data/faq_docs.json") -> int:
        """
        Load FAQ documents từ file JSON vào vector store.

        Args:
            filepath: Đường dẫn file FAQ JSON

        Returns:
            Số documents đã load.
        """
        if not os.path.exists(filepath):
            return 0

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                faq_data = json.load(f)
        except (json.JSONDecodeError, IOError):
            return 0

        count = 0
        for item in faq_data:
            text = item.get("content", item.get("text", ""))
            metadata = {
                k: v for k, v in item.items()
                if k not in ("content", "text")
            }
            if text:
                self.add_document(text, metadata)
                count += 1

        return count

    def get_formatted(self, query: str, n_results: int = 3) -> str:
        """
        Tìm kiếm và format kết quả thành string cho prompt injection.

        Args:
            query: Câu truy vấn
            n_results: Số kết quả

        Returns:
            String đã format.
        """
        results = self.search(query, n_results)
        if not results:
            return "Không tìm thấy thông tin liên quan."

        lines = []
        for i, r in enumerate(results, 1):
            category = r["metadata"].get("category", "general")
            lines.append(f"{i}. [{category}] {r['document']}")
        return "\n".join(lines)

    def count(self) -> int:
        """Đếm số documents trong collection."""
        return self._collection.count()

    def clear(self) -> None:
        """Xóa toàn bộ semantic memory."""
        self._client.delete_collection(self._collection.name)
        self._collection = self._client.get_or_create_collection(
            name="knowledge_base",
            metadata={"hnsw:space": "cosine"},
        )
        self._doc_count = 0

    def __repr__(self) -> str:
        return f"SemanticMemory(documents={self.count()})"
