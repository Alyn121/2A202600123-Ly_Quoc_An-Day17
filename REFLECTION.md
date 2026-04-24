# REFLECTION.md - Lab #17: Multi-Memory Agent

## 1. Memory nào giúp agent nhất?

**Long-term Profile Memory** là loại memory giúp agent nhiều nhất trong hầu hết các use case. Khi agent nhớ được tên, sở thích, dị ứng, nghề nghiệp của người dùng, nó có thể cá nhân hóa mọi câu trả lời một cách tự nhiên. Điều này tạo ra trải nghiệm "thông minh" nhất từ góc nhìn người dùng.

**Semantic Memory** cũng rất hữu ích cho các tác vụ cần kiến thức chuyên môn. Thay vì dựa hoàn toàn vào training data của LLM, agent có thể truy xuất thông tin chính xác từ knowledge base.

## 2. Memory nào rủi ro nhất nếu retrieve sai?

**Long-term Profile Memory** là rủi ro nhất nếu retrieve sai hoặc lưu sai thông tin:
- Nếu agent nhớ sai dị ứng (ví dụ: nhớ "sữa bò" thay vì "đậu nành"), có thể gây hại sức khỏe nếu gợi ý món ăn.
- Nếu agent nhớ sai tên hoặc thông tin cá nhân, tạo trải nghiệm khó chịu.
- Profile facts được dùng xuyên suốt mọi cuộc hội thoại, nên một lỗi nhỏ ảnh hưởng rộng.

**Episodic Memory** cũng rủi ro nếu ghi nhận bài học sai hoặc tóm tắt không chính xác.

## 3. Rủi ro PII/Privacy

### Các rủi ro chính:
1. **Lưu trữ PII trong Redis/JSON**: Profile lưu tên, tuổi, dị ứng, nghề nghiệp. Khi dùng Redis, data nằm trong memory server — nhanh nhưng cần cấu hình `requirepass` và firewall. Khi fallback sang JSON, data là plaintext trên disk.
2. **Episodic Memory chứa context nhạy cảm**: Episodes có thể chứa thông tin về sức khỏe, công việc, vấn đề cá nhân.
3. **Semantic search leakage**: Nếu documents chứa thông tin nhạy cảm, semantic search có thể retrieve không phù hợp.
4. **LLM API exposure**: Mỗi lần gọi API, toàn bộ memory context (bao gồm PII) được gửi qua network đến OpenRouter/Google.

### Memory nhạy cảm nhất:
**Long-term Profile (Redis/JSON)** > **Episodic** > **Short-term** > **Semantic**

Profile chứa thông tin cá nhân trực tiếp nhất và persist lâu nhất. Redis hỗ trợ TTL (Time-to-Live) giúp tự động xóa sensitive data sau thời gian nhất định — đây là ưu điểm lớn so với JSON file.

## 4. Nếu user yêu cầu xóa memory?

### Quy trình xóa đề xuất:
1. **Short-term**: Xóa ngay lập tức (chỉ trong RAM, `clear()`)
2. **Long-term Profile (Redis)**: Dùng `HDEL` để xóa fact cụ thể, hoặc `DELETE` key để xóa toàn bộ. Redis hỗ trợ `EXPIRE` để tự động xóa sau TTL.
3. **Long-term Profile (JSON fallback)**: Xóa fact cụ thể hoặc toàn bộ profile từ JSON file.
4. **Episodic**: Xóa episode cụ thể hoặc toàn bộ từ JSON file
5. **Semantic**: Xóa document khỏi ChromaDB collection

### Thách thức:
- Cần xóa ở **tất cả** backends, không chỉ một
- LLM đã "thấy" thông tin qua API calls → không thể thu hồi
- Nên có cơ chế **consent** trước khi lưu mỗi loại memory
- **TTL đã được implement** trong Redis backend: có thể đặt `set_ttl(seconds)` cho sensitive data

## 5. Điều gì sẽ làm system fail khi scale?

### Limitations kỹ thuật:
1. **Redis dependency**: Profile dùng Redis (với JSON fallback). Redis cần được cài và chạy riêng. Nếu Redis down, agent tự động fallback sang JSON nhưng mất tính năng TTL.
2. **Episodic vẫn dùng JSON**: Episodic memory chưa migrate sang database, có thể gặp race condition khi multi-user.
3. **ChromaDB in-memory**: Mất data khi restart. Cần chuyển sang persistent mode hoặc managed service.
4. **Token budget naive**: Hiện dùng word count estimate. Khi memory lớn, cần tokenizer thật (tiktoken) để trim chính xác.
5. **LLM-based extraction**: Mỗi message cần 2-3 LLM calls (chat + extract facts + check episode). Chi phí tăng 3x.
6. **No embedding model choice**: ChromaDB dùng default embedding, không tối ưu cho tiếng Việt.

### Giải pháp đã áp dụng:
- ✅ **Redis cho profile**: Atomic operations (HSET/HGET), TTL built-in, graceful fallback sang JSON
- ✅ **Sliding window** cho short-term: Tự động trim khi vượt quá max_messages

### Giải pháp đề xuất tiếp theo:
- Dùng Redis cho episodic memory (RPUSH/LRANGE)
- Dùng PostgreSQL + pgvector cho semantic search
- Batch extraction thay vì per-message
- Implement caching cho frequent profile lookups
- Dùng message queue cho async memory operations

## 6. Đánh giá tổng thể

### Điểm mạnh:
- Full 4 memory types với interface rõ ràng
- **Redis backend** cho long-term profile: nhanh, hỗ trợ TTL, atomic operations
- **Graceful fallback**: Tự động chuyển sang JSON khi Redis không khả dụng
- LangGraph state/router pattern sạch
- Conflict handling với logging
- **Sliding window** cho short-term memory: tự động trim conversation buffer
- Benchmark tự động với 10 scenarios

### Điểm yếu:
- Episodic memory chưa dùng Redis
- Extraction accuracy phụ thuộc vào LLM
- Không có authentication/authorization cho memory access
- Chưa có encryption cho sensitive data (Redis hỗ trợ TLS nhưng chưa cấu hình)
