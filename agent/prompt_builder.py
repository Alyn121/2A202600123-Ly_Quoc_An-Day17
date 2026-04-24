"""
Prompt Builder - Memory Injection vào System Prompt

Build system prompt với 4 sections rõ ràng:
- [THÔNG TIN NGƯỜI DÙNG]: Facts từ long-term profile
- [SỰ KIỆN ĐÃ QUA]: Relevant episodic memories
- [KIẾN THỨC LIÊN QUAN]: Semantic search results
- [HỘI THOẠI GẦN ĐÂY]: Short-term message history
"""


def build_system_prompt(
    user_profile: str,
    episodes: str,
    semantic_hits: str,
    recent_conversation: str,
    memory_budget: int = 2000,
) -> str:
    """
    Build system prompt với memory injection.

    Args:
        user_profile: Formatted string từ long-term profile
        episodes: Formatted string từ episodic memory
        semantic_hits: Formatted string từ semantic search
        recent_conversation: Formatted string từ short-term memory
        memory_budget: Token budget (word count estimate)

    Returns:
        System prompt hoàn chỉnh.
    """
    base_prompt = """Bạn là một trợ lý AI thông minh, thân thiện, và có trí nhớ tốt. 
Bạn nhớ thông tin về người dùng và sử dụng chúng để trả lời phù hợp hơn.
Bạn luôn trả lời bằng tiếng Việt.

Quy tắc:
1. Sử dụng thông tin trong memory để cá nhân hóa câu trả lời.
2. Nếu người dùng cung cấp thông tin mới mâu thuẫn với thông tin cũ, ưu tiên thông tin MỚI.
3. Không bịa đặt thông tin không có trong memory.
4. Trả lời tự nhiên, không đề cập trực tiếp đến "memory" hay "database".
5. Khi người dùng hỏi về kiến thức cụ thể, tham khảo phần kiến thức liên quan."""

    memory_sections = []

    # Section 1: User Profile
    memory_sections.append(f"""
=== THÔNG TIN NGƯỜI DÙNG ===
{user_profile}""")

    # Section 2: Episodic Memories
    memory_sections.append(f"""
=== SỰ KIỆN ĐÃ QUA ===
{episodes}""")

    # Section 3: Semantic Knowledge
    memory_sections.append(f"""
=== KIẾN THỨC LIÊN QUAN ===
{semantic_hits}""")

    # Section 4: Recent Conversation
    memory_sections.append(f"""
=== HỘI THOẠI GẦN ĐÂY ===
{recent_conversation}""")

    # Combine all sections
    full_memory = "\n".join(memory_sections)

    # Trim nếu vượt quá budget (ước tính bằng word count)
    words = full_memory.split()
    if len(words) > memory_budget:
        full_memory = " ".join(words[:memory_budget]) + "\n... (đã cắt bớt do giới hạn token)"

    return f"{base_prompt}\n\n--- MEMORY CONTEXT ---\n{full_memory}\n--- END MEMORY ---"


def build_no_memory_prompt() -> str:
    """
    Build system prompt KHÔNG có memory (dùng cho benchmark no-memory).

    Returns:
        System prompt đơn giản không có memory.
    """
    return """Bạn là một trợ lý AI thông minh và thân thiện. 
Bạn luôn trả lời bằng tiếng Việt.
Bạn KHÔNG có bất kỳ thông tin nào về người dùng từ trước.
Mỗi cuộc hội thoại là hoàn toàn mới."""


def estimate_token_count(text: str) -> int:
    """
    Ước lượng token count dựa trên word count.
    Tiếng Việt ~1.5 tokens/word.

    Args:
        text: Text cần ước lượng

    Returns:
        Ước lượng số tokens.
    """
    words = text.split()
    return int(len(words) * 1.5)
