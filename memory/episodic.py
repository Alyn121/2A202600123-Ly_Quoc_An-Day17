"""
Episodic Memory - JSON List Store

Lưu trữ các episode (sự kiện, task outcomes, bài học) dưới dạng JSON list.
Mỗi episode có summary, outcome, timestamp, và tags.
"""

import json
import os
from datetime import datetime
from typing import Optional


class EpisodicMemory:
    """Episodic memory lưu các episode quan trọng dưới dạng JSON list."""

    def __init__(self, filepath: str = "data/episodes.json"):
        """
        Khởi tạo episodic memory.

        Args:
            filepath: Đường dẫn file JSON để persist data.
        """
        self.filepath = filepath
        self._episodes: list[dict] = []
        self.load()

    def load(self) -> None:
        """Load episodes từ file JSON."""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    self._episodes = json.load(f)
            except (json.JSONDecodeError, IOError):
                self._episodes = []

    def save(self) -> None:
        """Lưu episodes xuống file JSON."""
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self._episodes, f, ensure_ascii=False, indent=2)

    def add_episode(
        self,
        summary: str,
        outcome: str,
        tags: Optional[list[str]] = None,
    ) -> dict:
        """
        Thêm một episode mới.

        Args:
            summary: Tóm tắt sự kiện/task
            outcome: Kết quả/bài học rút ra
            tags: Các tags phân loại (optional)

        Returns:
            Dict chứa episode vừa tạo.
        """
        episode = {
            "id": len(self._episodes) + 1,
            "summary": summary,
            "outcome": outcome,
            "tags": tags or [],
            "timestamp": datetime.now().isoformat(),
        }
        self._episodes.append(episode)
        self.save()
        return episode

    def get_episodes(self, n: Optional[int] = None) -> list[dict]:
        """
        Lấy n episodes gần nhất.

        Args:
            n: Số episodes cần lấy. None = lấy tất cả.

        Returns:
            List các episodes.
        """
        if n is None:
            return list(self._episodes)
        return list(self._episodes[-n:])

    def search(self, keyword: str) -> list[dict]:
        """
        Tìm kiếm episodes theo keyword.

        Args:
            keyword: Từ khóa tìm kiếm

        Returns:
            List các episodes chứa keyword.
        """
        keyword_lower = keyword.lower()
        results = []
        for ep in self._episodes:
            if (
                keyword_lower in ep["summary"].lower()
                or keyword_lower in ep["outcome"].lower()
                or any(keyword_lower in tag.lower() for tag in ep.get("tags", []))
            ):
                results.append(ep)
        return results

    def get_formatted(self, n: Optional[int] = 5) -> str:
        """
        Format episodes thành string cho prompt injection.

        Args:
            n: Số episodes gần nhất cần format.

        Returns:
            String đã format.
        """
        episodes = self.get_episodes(n)
        if not episodes:
            return "Chưa có episode nào được ghi nhận."

        lines = []
        for ep in episodes:
            tags_str = ", ".join(ep.get("tags", []))
            lines.append(
                f"- [{ep['timestamp'][:10]}] {ep['summary']} → {ep['outcome']}"
                + (f" (tags: {tags_str})" if tags_str else "")
            )
        return "\n".join(lines)

    def clear(self) -> None:
        """Xóa toàn bộ episodic memory."""
        self._episodes.clear()
        self.save()

    def count(self) -> int:
        """Đếm số episodes."""
        return len(self._episodes)

    def __repr__(self) -> str:
        return f"EpisodicMemory(episodes={self.count()})"
