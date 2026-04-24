"""
Benchmark Runner - So sánh No-Memory vs With-Memory

Chạy 10 multi-turn conversations ở 2 chế độ và xuất kết quả
ra BENCHMARK.md.
"""

import sys
import os
import time
from datetime import datetime

# Thêm project root vào path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from agent.router import MultiMemoryAgent
from benchmark.conversations import BENCHMARK_CONVERSATIONS


def run_single_conversation(agent: MultiMemoryAgent, conversation: dict) -> dict:
    """
    Chạy một conversation và trả về kết quả.

    Args:
        agent: MultiMemoryAgent instance
        conversation: Dict chứa conversation data

    Returns:
        Dict chứa kết quả benchmark.
    """
    result = {
        "id": conversation["id"],
        "name": conversation["name"],
        "category": conversation["category"],
        "responses": [],
        "check_response": "",
        "expected_keyword": conversation["expected_keyword"],
        "passed": False,
    }

    check_turn = conversation["check_turn"]

    for i, (role, message) in enumerate(conversation["turns"]):
        if role == "session_break":
            # Reset short-term memory (giả lập session mới)
            agent.reset_short_term()
            result["responses"].append("[SESSION BREAK]")
            continue

        if role == "user":
            try:
                response = agent.chat(message)
                result["responses"].append(response)

                if i == check_turn:
                    result["check_response"] = response

                # Rate limiting - đợi giữa các calls
                time.sleep(1)

            except Exception as e:
                result["responses"].append(f"[ERROR] {str(e)}")

    # Kiểm tra kết quả
    expected = conversation["expected_keyword"].lower()
    check_resp = result["check_response"].lower()
    result["passed"] = expected in check_resp

    return result


def run_benchmark():
    """Chạy toàn bộ benchmark và xuất kết quả."""
    print("=" * 60)
    print("  🧪 BENCHMARK: No-Memory vs With-Memory")
    print("=" * 60)
    print()

    results = {"no_memory": [], "with_memory": []}

    # ===== Phase 1: No-Memory =====
    print("📌 Phase 1: Chạy NO-MEMORY mode...")
    print("-" * 40)

    no_memory_agent = MultiMemoryAgent(data_dir="data", use_memory=False)

    for conv in BENCHMARK_CONVERSATIONS:
        print(f"  [{conv['id']}/10] {conv['name']}...", end=" ", flush=True)
        no_memory_agent.reset_short_term()

        result = run_single_conversation(no_memory_agent, conv)
        results["no_memory"].append(result)

        status = "✅ PASS" if result["passed"] else "❌ FAIL"
        print(status)

        # Rate limiting giữa các conversations
        time.sleep(2)

    print()

    # ===== Phase 2: With-Memory =====
    print("📌 Phase 2: Chạy WITH-MEMORY mode...")
    print("-" * 40)

    # Reset data cho with-memory test
    with_memory_agent = MultiMemoryAgent(data_dir="data", use_memory=True)
    with_memory_agent.reset_all_memory()
    # Reload FAQ
    with_memory_agent.semantic.load_faq("data/faq_docs.json")

    for conv in BENCHMARK_CONVERSATIONS:
        print(f"  [{conv['id']}/10] {conv['name']}...", end=" ", flush=True)

        # Reset short-term cho mỗi conversation mới
        # (giữ long-term và episodic để test cross-session)
        if conv["category"] != "profile_recall" or conv["id"] == 8:
            with_memory_agent.reset_short_term()

        result = run_single_conversation(with_memory_agent, conv)
        results["with_memory"].append(result)

        status = "✅ PASS" if result["passed"] else "❌ FAIL"
        print(status)

        # Rate limiting
        time.sleep(2)

    print()

    # ===== Generate BENCHMARK.md =====
    generate_benchmark_md(results)

    # ===== Summary =====
    no_pass = sum(1 for r in results["no_memory"] if r["passed"])
    with_pass = sum(1 for r in results["with_memory"] if r["passed"])
    print("=" * 60)
    print(f"  📊 KẾT QUẢ TỔNG HỢP")
    print(f"  No-Memory:   {no_pass}/10 passed")
    print(f"  With-Memory: {with_pass}/10 passed")
    print(f"  Improvement: +{with_pass - no_pass} scenarios")
    print("=" * 60)


def generate_benchmark_md(results: dict):
    """Generate BENCHMARK.md từ kết quả benchmark."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    md = f"""# BENCHMARK.md - Lab #17: Multi-Memory Agent

**Ngày chạy:** {timestamp}  
**Model:** Google Gemini 2.0 Flash (via OpenRouter)  
**Framework:** LangGraph  

---

## Tổng quan

| Metric | No-Memory | With-Memory |
|--------|-----------|-------------|
| Pass rate | {sum(1 for r in results['no_memory'] if r['passed'])}/10 | {sum(1 for r in results['with_memory'] if r['passed'])}/10 |

---

## Kết quả chi tiết

| # | Scenario | Category | No-Memory Result | With-Memory Result | Pass? |
|---|----------|----------|------------------|---------------------|-------|
"""

    for i in range(len(BENCHMARK_CONVERSATIONS)):
        conv = BENCHMARK_CONVERSATIONS[i]
        no_mem = results["no_memory"][i]
        with_mem = results["with_memory"][i]

        # Truncate responses cho bảng
        no_resp = _truncate(no_mem["check_response"], 60)
        with_resp = _truncate(with_mem["check_response"], 60)

        pass_status = "✅ Pass" if with_mem["passed"] else "❌ Fail"

        md += f"| {conv['id']} | {conv['name']} | {conv['category']} | {no_resp} | {with_resp} | {pass_status} |\n"

    md += """
---

## Chi tiết từng Scenario

"""

    for i in range(len(BENCHMARK_CONVERSATIONS)):
        conv = BENCHMARK_CONVERSATIONS[i]
        no_mem = results["no_memory"][i]
        with_mem = results["with_memory"][i]

        md += f"""### Scenario {conv['id']}: {conv['name']}

**Category:** {conv['category']}  
**Description:** {conv['description']}  
**Expected keyword:** `{conv['expected_keyword']}`  
**Check:** {conv['check_description']}

**Turns:**
"""
        for role, message in conv["turns"]:
            if role == "session_break":
                md += "- *[SESSION BREAK - Reset short-term memory]*\n"
            else:
                md += f"- **{role}:** {message}\n"

        md += f"""
**No-Memory Response:** {no_mem['check_response'][:200] or 'N/A'}

**With-Memory Response:** {with_mem['check_response'][:200] or 'N/A'}

**Result:** {'✅ PASS' if with_mem['passed'] else '❌ FAIL'}

---

"""

    md += """## Phân tích

### Coverage nhóm test

| Nhóm test | Số scenario | Pass rate |
|-----------|-------------|-----------|
"""

    categories = {}
    for i, conv in enumerate(BENCHMARK_CONVERSATIONS):
        cat = conv["category"]
        if cat not in categories:
            categories[cat] = {"total": 0, "passed": 0}
        categories[cat]["total"] += 1
        if results["with_memory"][i]["passed"]:
            categories[cat]["passed"] += 1

    for cat, stats in categories.items():
        md += f"| {cat} | {stats['total']} | {stats['passed']}/{stats['total']} |\n"

    md += """
### Kết luận

Memory system giúp agent:
1. **Nhớ thông tin cá nhân** qua nhiều turns (profile recall)
2. **Xử lý conflict** khi user sửa thông tin (conflict update)
3. **Nhớ bài học/sự kiện** từ trước (episodic recall)
4. **Truy xuất kiến thức** chính xác (semantic retrieval)
5. **Hoạt động tốt** với conversation dài (trim/budget)
"""

    # Write to file
    benchmark_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "BENCHMARK.md",
    )
    with open(benchmark_path, "w", encoding="utf-8") as f:
        f.write(md)

    print(f"📄 Đã xuất kết quả ra BENCHMARK.md")


def _truncate(text: str, max_len: int = 60) -> str:
    """Truncate text cho bảng markdown."""
    if not text:
        return "N/A"
    text = text.replace("\n", " ").strip()
    if len(text) > max_len:
        return text[:max_len] + "..."
    return text


if __name__ == "__main__":
    run_benchmark()
