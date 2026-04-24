"""
MemoryState - LangGraph State Definition

Định nghĩa state cho LangGraph graph, chứa tất cả thông tin
cần thiết để agent hoạt động với multi-memory.
"""

from typing import Any
from typing_extensions import TypedDict


class MemoryState(TypedDict):
    """State cho LangGraph multi-memory agent.

    Attributes:
        messages: Danh sách messages (format OpenAI) để gửi cho LLM
        current_input: Input hiện tại từ user
        user_profile: Thông tin profile dài hạn của user
        episodes: Các episodic memories liên quan
        semantic_hits: Kết quả semantic search liên quan
        memory_budget: Token budget cho memory injection (word count estimate)
        response: Response từ LLM
        extracted_facts: Các facts được extract từ cuộc hội thoại
        episode_to_save: Episode cần lưu (nếu có)
    """
    messages: list[dict[str, str]]
    current_input: str
    user_profile: dict[str, Any]
    episodes: list[dict]
    semantic_hits: list[str]
    memory_budget: int
    response: str
    extracted_facts: dict[str, Any]
    episode_to_save: dict
