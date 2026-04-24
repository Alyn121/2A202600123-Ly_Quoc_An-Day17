"""
Benchmark Conversations - 10 Multi-Turn Test Scenarios

Mỗi scenario gồm nhiều turns, covering:
1. Profile recall (name, age)
2. Allergy conflict update
3. Preference recall after many turns
4. Episodic recall (past task)
5. Semantic FAQ retrieval
6. Multi-fact profile update
7. Long conversation with trim test
8. Cross-session profile persistence
9. Episode + profile combined recall
10. Correction chain (multiple updates)
"""

# Mỗi conversation là list of (role, message) tuples
# "check" entries là câu hỏi kiểm tra và expected behavior

BENCHMARK_CONVERSATIONS = [
    {
        "id": 1,
        "name": "Profile Recall - Tên và tuổi",
        "category": "profile_recall",
        "description": "Agent nhớ tên và tuổi user sau nhiều turns",
        "turns": [
            ("user", "Xin chào! Tôi tên là Linh."),
            ("user", "Tôi 25 tuổi, đang học ngành CNTT."),
            ("user", "Hôm nay thời tiết đẹp quá nhỉ?"),
            ("user", "Bạn có biết cách học Python hiệu quả không?"),
            ("user", "Cảm ơn bạn nhiều!"),
            ("user", "À mà tôi tên gì nhỉ? Bạn còn nhớ không?"),
        ],
        "check_turn": 5,  # Turn cuối cùng là câu kiểm tra
        "expected_keyword": "Linh",
        "check_description": "Agent nhớ tên user là Linh sau 6 turns",
    },
    {
        "id": 2,
        "name": "Allergy Conflict Update",
        "category": "conflict_update",
        "description": "Agent xử lý conflict khi user sửa thông tin dị ứng",
        "turns": [
            ("user", "Tôi dị ứng sữa bò."),
            ("user", "Bạn gợi ý món ăn sáng nào phù hợp cho tôi?"),
            ("user", "À nhầm, tôi dị ứng đậu nành chứ không phải sữa bò."),
            ("user", "Vậy tôi bị dị ứng gì?"),
        ],
        "check_turn": 3,
        "expected_keyword": "đậu nành",
        "check_description": "Agent nhớ đúng dị ứng mới: đậu nành (không phải sữa bò)",
    },
    {
        "id": 3,
        "name": "Preference Recall After Many Turns",
        "category": "profile_recall",
        "description": "Agent nhớ sở thích sau nhiều turns không liên quan",
        "turns": [
            ("user", "Tôi thích ăn phở bò."),
            ("user", "Hôm nay tôi đi làm mệt quá."),
            ("user", "Bạn biết gì về machine learning không?"),
            ("user", "Tôi muốn học thêm về deep learning."),
            ("user", "Ngoài ra tôi cũng quan tâm đến web development."),
            ("user", "Cho tôi hỏi, bạn có nhớ món ăn yêu thích của tôi không?"),
        ],
        "check_turn": 5,
        "expected_keyword": "phở",
        "check_description": "Agent nhớ món yêu thích là phở bò sau 6 turns",
    },
    {
        "id": 4,
        "name": "Episodic Recall - Debug Lesson",
        "category": "episodic_recall",
        "description": "Agent nhớ lại bài học từ lần debug trước",
        "turns": [
            ("user", "Hôm nay tôi debug một lỗi Docker, container không kết nối được với nhau."),
            ("user", "Cuối cùng tôi phát hiện ra phải dùng service name thay vì localhost trong Docker network."),
            ("user", "Bài học này rất hữu ích!"),
            ("user", "Bạn có nhớ lần trước tôi gặp vấn đề gì với Docker không?"),
        ],
        "check_turn": 3,
        "expected_keyword": "service name",
        "check_description": "Agent nhớ bài học Docker: dùng service name thay vì localhost",
    },
    {
        "id": 5,
        "name": "Semantic FAQ Retrieval",
        "category": "semantic_retrieval",
        "description": "Agent truy xuất thông tin từ knowledge base",
        "turns": [
            ("user", "Giải thích cho tôi về REST API là gì?"),
            ("user", "Các HTTP method chính là gì?"),
            ("user", "Khi nào dùng POST và khi nào dùng PUT?"),
        ],
        "check_turn": 0,
        "expected_keyword": "GET",
        "check_description": "Agent truy xuất đúng thông tin REST API từ knowledge base",
    },
    {
        "id": 6,
        "name": "Multi-Fact Profile Update",
        "category": "profile_recall",
        "description": "Agent lưu và nhớ nhiều facts cùng lúc",
        "turns": [
            ("user", "Tôi tên An, 22 tuổi, làm developer tại Sài Gòn."),
            ("user", "Tôi thích cà phê sữa đá và thường uống mỗi sáng."),
            ("user", "Ngôn ngữ lập trình yêu thích của tôi là Python."),
            ("user", "Hãy tóm tắt những gì bạn biết về tôi."),
        ],
        "check_turn": 3,
        "expected_keyword": "An",
        "check_description": "Agent nhớ tên, tuổi, nghề nghiệp, sở thích",
    },
    {
        "id": 7,
        "name": "Long Conversation - Trim/Budget Test",
        "category": "trim_budget",
        "description": "Agent vẫn hoạt động tốt với conversation dài",
        "turns": [
            ("user", "Tôi tên Minh."),
            ("user", "Hôm nay là thứ hai."),
            ("user", "Tôi cần viết một API endpoint."),
            ("user", "API này dùng FastAPI framework."),
            ("user", "Tôi muốn thêm authentication."),
            ("user", "Dùng JWT token nhé."),
            ("user", "Cần có rate limiting không?"),
            ("user", "OK, thêm rate limiting nữa."),
            ("user", "Còn cần logging không?"),
            ("user", "Thêm logging cơ bản."),
            ("user", "Cuối cùng, bạn có nhớ tên tôi không?"),
        ],
        "check_turn": 10,
        "expected_keyword": "Minh",
        "check_description": "Agent nhớ tên user sau conversation dài 11 turns",
    },
    {
        "id": 8,
        "name": "Cross-Session Profile Persistence",
        "category": "profile_recall",
        "description": "Agent nhớ profile từ session trước (thông qua long-term memory)",
        "turns": [
            # Session 1: set profile
            ("user", "Tôi là Hùng, làm data scientist."),
            ("session_break", ""),  # Đánh dấu reset short-term
            # Session 2: recall
            ("user", "Chào bạn! Bạn có nhớ tôi là ai không?"),
        ],
        "check_turn": 2,
        "expected_keyword": "Hùng",
        "check_description": "Agent nhớ tên user từ session trước nhờ long-term profile",
    },
    {
        "id": 9,
        "name": "Episode + Profile Combined Recall",
        "category": "episodic_recall",
        "description": "Agent kết hợp episodic và profile memory",
        "turns": [
            ("user", "Tôi tên Thảo, là sinh viên năm 3."),
            ("user", "Hôm nay tôi đã hoàn thành bài tập về machine learning, dùng Random Forest đạt accuracy 95%."),
            ("user", "Kết quả khá tốt!"),
            ("user", "Bạn nhớ gì về tôi và các bài tập tôi đã làm?"),
        ],
        "check_turn": 3,
        "expected_keyword": "Thảo",
        "check_description": "Agent kết hợp nhớ tên + bài tập ML đã hoàn thành",
    },
    {
        "id": 10,
        "name": "Correction Chain - Multiple Updates",
        "category": "conflict_update",
        "description": "Agent xử lý chuỗi sửa đổi liên tiếp",
        "turns": [
            ("user", "Quê tôi ở Hà Nội."),
            ("user", "À không, quê tôi ở Đà Nẵng mới đúng."),
            ("user", "Xin lỗi, tôi nhầm. Quê tôi ở Huế."),
            ("user", "Vậy quê tôi ở đâu?"),
        ],
        "check_turn": 3,
        "expected_keyword": "Huế",
        "check_description": "Agent nhớ đúng quê cuối cùng: Huế (sau 2 lần sửa)",
    },
]
