"""
LangGraph Router - Multi-Memory Agent Graph

Xây dựng LangGraph graph với 3 nodes chính:
1. retrieve_memory: Gom memory từ 4 backends vào state
2. generate_response: Gọi LLM với prompt đã inject memory
3. save_memory: Phân tích response, lưu facts/episodes mới

Flow: retrieve_memory → generate_response → save_memory
"""

import sys
import os

# Thêm project root vào path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langgraph.graph import StateGraph, END

from agent.state import MemoryState
from agent.llm_client import LLMClient
from agent.prompt_builder import build_system_prompt, build_no_memory_prompt
from memory.short_term import ShortTermMemory
from memory.long_term_profile import LongTermProfileMemory
from memory.episodic import EpisodicMemory
from memory.semantic import SemanticMemory


class MultiMemoryAgent:
    """Multi-Memory Agent sử dụng LangGraph."""

    def __init__(
        self,
        data_dir: str = "data",
        use_memory: bool = True,
    ):
        """
        Khởi tạo agent với 4 memory backends.

        Args:
            data_dir: Thư mục chứa data files
            use_memory: True = dùng memory, False = no-memory mode
        """
        self.use_memory = use_memory
        self.data_dir = data_dir

        # Khởi tạo LLM client
        self.llm = LLMClient()

        # Khởi tạo 4 memory backends
        self.short_term = ShortTermMemory(max_messages=20)
        self.long_term = LongTermProfileMemory(
            filepath=os.path.join(data_dir, "user_profile.json"),
            redis_url=os.getenv("REDIS_URL"),
            redis_prefix="agent:profile",
        )
        self.episodic = EpisodicMemory(
            filepath=os.path.join(data_dir, "episodes.json")
        )
        self.semantic = SemanticMemory(collection_name="knowledge_base")

        # Load FAQ vào semantic memory
        faq_path = os.path.join(data_dir, "faq_docs.json")
        loaded = self.semantic.load_faq(faq_path)
        if loaded > 0:
            print(f"[INFO] Đã load {loaded} FAQ documents vào semantic memory.")

        # Build LangGraph
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build LangGraph graph với 3 nodes."""
        builder = StateGraph(MemoryState)

        # Thêm nodes
        builder.add_node("retrieve_memory", self._retrieve_memory)
        builder.add_node("generate_response", self._generate_response)
        builder.add_node("save_memory", self._save_memory)

        # Định nghĩa flow
        builder.set_entry_point("retrieve_memory")
        builder.add_edge("retrieve_memory", "generate_response")
        builder.add_edge("generate_response", "save_memory")
        builder.add_edge("save_memory", END)

        return builder.compile()

    def _retrieve_memory(self, state: MemoryState) -> dict:
        """
        Node 1: Retrieve memory từ 4 backends.
        Gom tất cả memory liên quan vào state.
        """
        current_input = state["current_input"]

        if not self.use_memory:
            return {
                "user_profile": {},
                "episodes": [],
                "semantic_hits": [],
                "memory_budget": 2000,
            }

        # 1. Long-term profile
        profile = self.long_term.get_profile()

        # 2. Episodic memory - tìm episodes liên quan
        related_episodes = self.episodic.search(current_input)
        if not related_episodes:
            related_episodes = self.episodic.get_episodes(3)

        # 3. Semantic memory - tìm kiến thức liên quan
        semantic_results = self.semantic.search(current_input, n_results=3)
        semantic_texts = [r["document"] for r in semantic_results]

        return {
            "user_profile": profile,
            "episodes": related_episodes,
            "semantic_hits": semantic_texts,
            "memory_budget": 2000,
        }

    def _generate_response(self, state: MemoryState) -> dict:
        """
        Node 2: Generate response từ LLM.
        Inject memory vào prompt trước khi gọi LLM.
        """
        current_input = state["current_input"]

        if self.use_memory:
            # Build system prompt với memory injection
            profile_str = self.long_term.get_formatted()
            episodes_str = self.episodic.get_formatted(5)
            semantic_str = (
                "\n".join(state["semantic_hits"])
                if state["semantic_hits"]
                else "Không tìm thấy thông tin liên quan."
            )
            recent_str = self.short_term.get_formatted(10)

            system_prompt = build_system_prompt(
                user_profile=profile_str,
                episodes=episodes_str,
                semantic_hits=semantic_str,
                recent_conversation=recent_str,
                memory_budget=state.get("memory_budget", 2000),
            )
        else:
            system_prompt = build_no_memory_prompt()

        # Build messages
        messages = [{"role": "system", "content": system_prompt}]

        # Thêm recent messages cho context
        if self.use_memory:
            for msg in self.short_term.get_recent(6):
                messages.append(msg)

        # Thêm current input
        messages.append({"role": "user", "content": current_input})

        # Gọi LLM
        response = self.llm.chat(messages)

        return {
            "response": response,
            "messages": messages,
        }

    def _save_memory(self, state: MemoryState) -> dict:
        """
        Node 3: Save/update memory sau khi generate response.
        - Extract facts từ user input → update profile
        - Kiểm tra xem có nên save episode không
        """
        if not self.use_memory:
            return {"extracted_facts": {}, "episode_to_save": {}}

        current_input = state["current_input"]
        response = state["response"]

        # 1. Thêm vào short-term memory
        self.short_term.add("user", current_input)
        self.short_term.add("assistant", response)

        # 2. Extract facts từ user input
        extracted = self.llm.extract_facts(current_input)
        for key, value in extracted.items():
            result = self.long_term.update_fact(key, value)
            if result.get("conflict"):
                print(
                    f"  [CONFLICT] '{key}': '{result['old_value']}' → '{value}'"
                )

        # 3. Kiểm tra có nên save episode không
        conversation_snippet = f"User: {current_input}\nAssistant: {response}"
        episode_info = self.llm.should_save_episode(conversation_snippet)
        if episode_info:
            self.episodic.add_episode(
                summary=episode_info["summary"],
                outcome=episode_info["outcome"],
                tags=episode_info.get("tags", []),
            )

        return {
            "extracted_facts": extracted,
            "episode_to_save": episode_info or {},
        }

    def chat(self, user_input: str) -> str:
        """
        Xử lý một tin nhắn từ user.

        Args:
            user_input: Tin nhắn từ user

        Returns:
            Response từ agent.
        """
        # Tạo initial state
        initial_state: MemoryState = {
            "messages": [],
            "current_input": user_input,
            "user_profile": {},
            "episodes": [],
            "semantic_hits": [],
            "memory_budget": 2000,
            "response": "",
            "extracted_facts": {},
            "episode_to_save": {},
        }

        # Chạy graph
        result = self.graph.invoke(initial_state)
        return result["response"]

    def reset_short_term(self) -> None:
        """Reset short-term memory (bắt đầu cuộc hội thoại mới)."""
        self.short_term.clear()

    def reset_all_memory(self) -> None:
        """Reset toàn bộ memory."""
        self.short_term.clear()
        self.long_term.clear()
        self.episodic.clear()
        self.semantic.clear()

    def get_memory_status(self) -> dict:
        """Lấy trạng thái hiện tại của tất cả memory backends."""
        return {
            "short_term": {
                "messages": self.short_term.count(),
                "max": self.short_term.max_messages,
            },
            "long_term_profile": {
                "backend": self.long_term.backend_name,
                "facts": len(self.long_term.get_profile()),
                "conflicts": len(self.long_term.get_conflict_log()),
            },
            "episodic": {
                "episodes": self.episodic.count(),
            },
            "semantic": {
                "documents": self.semantic.count(),
            },
        }
