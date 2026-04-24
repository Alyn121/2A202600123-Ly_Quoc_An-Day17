"""
Main - Interactive Chat với Multi-Memory Agent

Entry point cho Lab #17: Multi-Memory Agent với LangGraph.
Hỗ trợ interactive chat mode với các lệnh đặc biệt.
"""

import sys
import os
import json

# Thêm project root vào path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

from agent.router import MultiMemoryAgent


def print_banner():
    """In banner khởi động."""
    print("=" * 60)
    print("  🧠 Multi-Memory Agent - Lab #17")
    print("  Powered by LangGraph + OpenRouter (Gemini)")
    print("=" * 60)
    print()
    print("Các lệnh đặc biệt:")
    print("  /status   - Xem trạng thái memory")
    print("  /profile  - Xem user profile hiện tại")
    print("  /episodes - Xem episodic memory")
    print("  /reset    - Reset short-term memory (bắt đầu hội thoại mới)")
    print("  /resetall - Reset toàn bộ memory")
    print("  /quit     - Thoát chương trình")
    print()
    print("-" * 60)


def handle_command(agent: MultiMemoryAgent, command: str) -> bool:
    """
    Xử lý lệnh đặc biệt.

    Returns:
        True nếu nên tiếp tục, False nếu nên thoát.
    """
    cmd = command.strip().lower()

    if cmd == "/quit" or cmd == "/exit":
        print("\n👋 Tạm biệt! Hẹn gặp lại.")
        return False

    elif cmd == "/status":
        status = agent.get_memory_status()
        print("\n📊 Trạng thái Memory:")
        print(f"  Short-term:  {status['short_term']['messages']}/{status['short_term']['max']} messages (sliding window)")
        backend = status['long_term_profile']['backend'].upper()
        print(f"  Profile:     {status['long_term_profile']['facts']} facts, {status['long_term_profile']['conflicts']} conflicts [{backend}]")
        print(f"  Episodic:    {status['episodic']['episodes']} episodes")
        print(f"  Semantic:    {status['semantic']['documents']} documents")
        print()

    elif cmd == "/profile":
        profile = agent.long_term.get_profile()
        if profile:
            print("\n👤 User Profile:")
            for key, value in profile.items():
                print(f"  {key}: {value}")
        else:
            print("\n👤 Chưa có thông tin profile nào.")
        print()

    elif cmd == "/episodes":
        episodes = agent.episodic.get_episodes()
        if episodes:
            print(f"\n📝 Episodic Memory ({len(episodes)} episodes):")
            for ep in episodes:
                tags = ", ".join(ep.get("tags", []))
                print(f"  [{ep['timestamp'][:16]}] {ep['summary']}")
                print(f"    → {ep['outcome']}")
                if tags:
                    print(f"    Tags: {tags}")
        else:
            print("\n📝 Chưa có episode nào.")
        print()

    elif cmd == "/reset":
        agent.reset_short_term()
        print("\n🔄 Đã reset short-term memory. Bắt đầu hội thoại mới.")
        print()

    elif cmd == "/resetall":
        confirm = input("⚠️  Bạn có chắc muốn xóa TOÀN BỘ memory? (y/n): ")
        if confirm.lower() == "y":
            agent.reset_all_memory()
            print("🗑️  Đã xóa toàn bộ memory.")
        else:
            print("❌ Hủy bỏ.")
        print()

    else:
        print(f"❓ Lệnh không hợp lệ: {cmd}")
        print()

    return True


def main():
    """Entry point chính."""
    print_banner()

    # Khởi tạo agent
    print("🚀 Đang khởi tạo agent...")
    try:
        agent = MultiMemoryAgent(data_dir="data", use_memory=True)
        print("✅ Agent đã sẵn sàng!\n")
    except Exception as e:
        print(f"❌ Lỗi khởi tạo: {e}")
        sys.exit(1)

    # Interactive chat loop
    while True:
        try:
            user_input = input("👤 Bạn: ").strip()

            if not user_input:
                continue

            # Kiểm tra lệnh đặc biệt
            if user_input.startswith("/"):
                should_continue = handle_command(agent, user_input)
                if not should_continue:
                    break
                continue

            # Gọi agent
            print("🤔 Đang suy nghĩ...")
            response = agent.chat(user_input)
            print(f"\n🤖 Trợ lý: {response}\n")

        except KeyboardInterrupt:
            print("\n\n👋 Tạm biệt!")
            break
        except Exception as e:
            print(f"\n❌ Lỗi: {e}\n")


if __name__ == "__main__":
    main()
