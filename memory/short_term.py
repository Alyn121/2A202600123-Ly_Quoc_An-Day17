"""
Short-Term Memory - Sliding Window Buffer

Lưu trữ các messages gần nhất trong cuộc hội thoại hiện tại.
Sử dụng sliding window để giới hạn số lượng messages.
"""

from typing import Optional


class ShortTermMemory:
    """Short-term memory dùng sliding window để lưu conversation buffer."""

    def __init__(self, max_messages: int = 20):
        """
        Khởi tạo short-term memory.

        Args:
            max_messages: Số messages tối đa giữ lại (default: 20)
        """
        self.max_messages = max_messages
        self._messages: list[dict] = []

    def add(self, role: str, content: str) -> None:
        """
        Thêm một message vào buffer.

        Args:
            role: Vai trò ("user" hoặc "assistant")
            content: Nội dung message
        """
        self._messages.append({"role": role, "content": content})
        # Trim nếu vượt quá giới hạn
        if len(self._messages) > self.max_messages:
            self._messages = self._messages[-self.max_messages:]

    def get_recent(self, n: Optional[int] = None) -> list[dict]:
        """
        Lấy n messages gần nhất.

        Args:
            n: Số messages cần lấy. None = lấy tất cả.

        Returns:
            List các messages gần nhất.
        """
        if n is None:
            return list(self._messages)
        return list(self._messages[-n:])

    def get_formatted(self, n: Optional[int] = None) -> str:
        """
        Lấy messages đã format thành string cho prompt injection.

        Args:
            n: Số messages cần lấy.

        Returns:
            String đã format.
        """
        messages = self.get_recent(n)
        if not messages:
            return "Chưa có cuộc hội thoại nào."

        lines = []
        for msg in messages:
            role_label = "Người dùng" if msg["role"] == "user" else "Trợ lý"
            lines.append(f"{role_label}: {msg['content']}")
        return "\n".join(lines)

    def clear(self) -> None:
        """Xóa toàn bộ short-term memory."""
        self._messages.clear()

    def count(self) -> int:
        """Đếm số messages hiện có."""
        return len(self._messages)

    def __repr__(self) -> str:
        return f"ShortTermMemory(messages={self.count()}, max={self.max_messages})"
