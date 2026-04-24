"""
LLM Client - OpenRouter API Wrapper

Sử dụng OpenAI Python client trỏ vào OpenRouter API.
Hỗ trợ chat completion và fact extraction.
"""

import os
import json
from typing import Optional

from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class LLMClient:
    """Wrapper cho LLM API (Cerebras) sử dụng OpenAI client."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ):
        """
        Khởi tạo LLM client.

        Args:
            api_key: Cerebras API key. Nếu None, đọc từ env CEREBRAS_API_KEY.
            model: Model ID. Nếu None, đọc từ env LLM_MODEL.
        """
        self.api_key = api_key or os.getenv("CEREBRAS_API_KEY", "")
        self.model = model or os.getenv("LLM_MODEL", "llama3.1-8b")

        self.client = OpenAI(
            base_url="https://api.cerebras.ai/v1",
            api_key=self.api_key,
        )

    def chat(self, messages: list[dict[str, str]]) -> str:
        """
        Gọi LLM để generate response.

        Args:
            messages: List messages theo format OpenAI

        Returns:
            Response text từ LLM.
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=1024,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            return f"[LLM Error] {str(e)}"

    def extract_facts(self, conversation_text: str) -> dict:
        """
        Gọi LLM để extract facts từ cuộc hội thoại.

        Args:
            conversation_text: Đoạn hội thoại cần phân tích

        Returns:
            Dict chứa các facts được extract.
        """
        extraction_prompt = """Bạn là một hệ thống trích xuất thông tin. Phân tích đoạn hội thoại sau và trích xuất các thông tin cá nhân/sở thích/dị ứng/etc. của người dùng.

Trả về kết quả dưới dạng JSON object với các key-value pairs.
Chỉ trích xuất thông tin RÕ RÀNG được người dùng nói ra.
Nếu người dùng SỬA LẠI thông tin cũ, chỉ trả về thông tin MỚI NHẤT.

Ví dụ:
- "Tôi tên là Linh" → {"tên": "Linh"}
- "Tôi dị ứng sữa bò" → {"dị_ứng": "sữa bò"}
- "À nhầm, tôi dị ứng đậu nành" → {"dị_ứng": "đậu nành"}

Chỉ trả về JSON, không giải thích thêm. Nếu không có thông tin, trả về {}."""

        messages = [
            {"role": "system", "content": extraction_prompt},
            {"role": "user", "content": conversation_text},
        ]

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.0,
                max_tokens=512,
            )
            text = response.choices[0].message.content or "{}"
            # Tìm và parse JSON từ response
            text = text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            text = text.strip()
            return json.loads(text)
        except (json.JSONDecodeError, Exception):
            return {}

    def should_save_episode(self, conversation_text: str) -> Optional[dict]:
        """
        Xác định xem cuộc hội thoại có nên được lưu thành episode hay không.

        Args:
            conversation_text: Đoạn hội thoại cần phân tích

        Returns:
            Dict chứa episode info nếu nên lưu, None nếu không.
        """
        episode_prompt = """Phân tích đoạn hội thoại sau. Nếu có một task/sự kiện quan trọng đã hoàn thành hoặc một bài học rõ ràng, hãy tóm tắt thành một episode.

Trả về JSON với format:
{"save": true, "summary": "tóm tắt ngắn", "outcome": "kết quả/bài học", "tags": ["tag1", "tag2"]}

Nếu không có gì đáng lưu:
{"save": false}

Chỉ trả về JSON, không giải thích thêm."""

        messages = [
            {"role": "system", "content": episode_prompt},
            {"role": "user", "content": conversation_text},
        ]

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.0,
                max_tokens=256,
            )
            text = response.choices[0].message.content or '{"save": false}'
            text = text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            text = text.strip()
            result = json.loads(text)
            if result.get("save", False):
                return {
                    "summary": result.get("summary", ""),
                    "outcome": result.get("outcome", ""),
                    "tags": result.get("tags", []),
                }
            return None
        except (json.JSONDecodeError, Exception):
            return None
