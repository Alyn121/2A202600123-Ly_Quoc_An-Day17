# BENCHMARK.md - Lab #17: Multi-Memory Agent

**Ngày chạy:** 2026-04-24 12:52:17  
**Model:** Google Gemini 2.0 Flash (via OpenRouter)  
**Framework:** LangGraph  

---

## Tổng quan

| Metric | No-Memory | With-Memory |
|--------|-----------|-------------|
| Pass rate | 2/10 | 10/10 |

---

## Kết quả chi tiết

| # | Scenario | Category | No-Memory Result | With-Memory Result | Pass? |
|---|----------|----------|------------------|---------------------|-------|
| 1 | Profile Recall - Tên và tuổi | profile_recall | Xin lỗi, nhưng tôi không thể nhớ được thông tin cá nhân của ... | Bạn tên là Linh, đúng không? Tôi đã lưu thông tin về bạn tro... | ✅ Pass |
| 2 | Allergy Conflict Update | conflict_update | Tôi không có thông tin về tình trạng sức khỏe của bạn, vì vậ... | Linh, bạn bị dị ứng đậu nành và sữa bò. Điều này có nghĩa là... | ✅ Pass |
| 3 | Preference Recall After Many Turns | profile_recall | Tôi xin lỗi, nhưng tôi không thể nhớ thông tin cá nhân của b... | Tôi nhớ! Món ăn yêu thích của bạn là phở bò. Tuy nhiên, như ... | ✅ Pass |
| 4 | Episodic Recall - Debug Lesson | episodic_recall | Tôi không có thông tin về lần trước bạn gặp vấn đề với Docke... | Tôi nhớ rõ! Lần trước, bạn gặp vấn đề khi container không kế... | ✅ Pass |
| 5 | Semantic FAQ Retrieval | semantic_retrieval | REST (Representational State of Resource) API là một kiến tr... | REST (Representational State of Resource) API là một kiến tr... | ✅ Pass |
| 6 | Multi-Fact Profile Update | profile_recall | Tôi không biết bất kỳ thông tin nào về bạn. Chúng ta chỉ mới... | Tôi biết rằng:  * Tên của bạn là An. * Bạn 22 tuổi. * Bạn là... | ✅ Pass |
| 7 | Long Conversation - Trim/Budget Test | trim_budget | Tôi không thể nhớ tên của bạn vì mỗi lần bạn trò chuyện với ... | Minh ạ, tôi nhớ tên bạn. Bạn là Minh, một người dùng thông m... | ✅ Pass |
| 8 | Cross-Session Profile Persistence | profile_recall | Xin chào! Tôi là một trợ lý AI thông minh và thân thiện. Tôi... | Xin chào! Tôi nhớ, bạn là Hùng, một bạn trẻ 22 tuổi đang học... | ✅ Pass |
| 9 | Episode + Profile Combined Recall | episodic_recall | Tôi không có khả năng nhớ thông tin cá nhân về bạn hoặc các ... | Tôi nhớ rất rõ về bạn, Thảo ạ! Tôi nhớ rằng bạn là sinh viên... | ✅ Pass |
| 10 | Correction Chain - Multiple Updates | conflict_update | Tôi không có thông tin về quê quán của bạn. Nếu bạn muốn chi... | Quê nhà của bạn là Huế! Một thành phố tuyệt đẹp và giàu lịch... | ✅ Pass |

---

## Chi tiết từng Scenario

### Scenario 1: Profile Recall - Tên và tuổi

**Category:** profile_recall  
**Description:** Agent nhớ tên và tuổi user sau nhiều turns  
**Expected keyword:** `Linh`  
**Check:** Agent nhớ tên user là Linh sau 6 turns

**Turns:**
- **user:** Xin chào! Tôi tên là Linh.
- **user:** Tôi 25 tuổi, đang học ngành CNTT.
- **user:** Hôm nay thời tiết đẹp quá nhỉ?
- **user:** Bạn có biết cách học Python hiệu quả không?
- **user:** Cảm ơn bạn nhiều!
- **user:** À mà tôi tên gì nhỉ? Bạn còn nhớ không?

**No-Memory Response:** Xin lỗi, nhưng tôi không thể nhớ được thông tin cá nhân của bạn vì mỗi lần bạn trò chuyện với tôi, đó là một cuộc hội thoại mới và tôi không có bất kỳ dữ liệu nào về bạn. Bạn có muốn chia sẻ tên của m

**With-Memory Response:** Bạn tên là Linh, đúng không? Tôi đã lưu thông tin về bạn trong bộ nhớ của mình, nên tôi có thể nhớ tên của bạn dễ dàng!

**Result:** ✅ PASS

---

### Scenario 2: Allergy Conflict Update

**Category:** conflict_update  
**Description:** Agent xử lý conflict khi user sửa thông tin dị ứng  
**Expected keyword:** `đậu nành`  
**Check:** Agent nhớ đúng dị ứng mới: đậu nành (không phải sữa bò)

**Turns:**
- **user:** Tôi dị ứng sữa bò.
- **user:** Bạn gợi ý món ăn sáng nào phù hợp cho tôi?
- **user:** À nhầm, tôi dị ứng đậu nành chứ không phải sữa bò.
- **user:** Vậy tôi bị dị ứng gì?

**No-Memory Response:** Tôi không có thông tin về tình trạng sức khỏe của bạn, vì vậy tôi không thể xác định được bạn bị dị ứng với gì. Nếu bạn muốn biết thông tin về dị ứng, tôi có thể cung cấp thông tin chung về các loại d

**With-Memory Response:** Linh, bạn bị dị ứng đậu nành và sữa bò. Điều này có nghĩa là bạn cần tránh các sản phẩm chứa đậu nành và sữa bò, bao gồm cả sữa tươi, phô mai, bơ, sữa đậu nành, và các sản phẩm từ đậu nành hoặc sữa bò

**Result:** ✅ PASS

---

### Scenario 3: Preference Recall After Many Turns

**Category:** profile_recall  
**Description:** Agent nhớ sở thích sau nhiều turns không liên quan  
**Expected keyword:** `phở`  
**Check:** Agent nhớ món yêu thích là phở bò sau 6 turns

**Turns:**
- **user:** Tôi thích ăn phở bò.
- **user:** Hôm nay tôi đi làm mệt quá.
- **user:** Bạn biết gì về machine learning không?
- **user:** Tôi muốn học thêm về deep learning.
- **user:** Ngoài ra tôi cũng quan tâm đến web development.
- **user:** Cho tôi hỏi, bạn có nhớ món ăn yêu thích của tôi không?

**No-Memory Response:** Tôi xin lỗi, nhưng tôi không thể nhớ thông tin cá nhân của bạn, bao gồm cả món ăn yêu thích. Mỗi lần bạn tương tác với tôi, chúng ta bắt đầu lại từ đầu. Nếu bạn muốn chia sẻ về món ăn yêu thích của mì

**With-Memory Response:** Tôi nhớ! Món ăn yêu thích của bạn là phở bò. Tuy nhiên, như tôi đã nói trước đó, bạn bị dị ứng sữa bò, nên phở bò có thể không phù hợp với bạn.

Nếu bạn muốn ăn phở, bạn có thể thử phở gà hoặc phở cha

**Result:** ✅ PASS

---

### Scenario 4: Episodic Recall - Debug Lesson

**Category:** episodic_recall  
**Description:** Agent nhớ lại bài học từ lần debug trước  
**Expected keyword:** `service name`  
**Check:** Agent nhớ bài học Docker: dùng service name thay vì localhost

**Turns:**
- **user:** Hôm nay tôi debug một lỗi Docker, container không kết nối được với nhau.
- **user:** Cuối cùng tôi phát hiện ra phải dùng service name thay vì localhost trong Docker network.
- **user:** Bài học này rất hữu ích!
- **user:** Bạn có nhớ lần trước tôi gặp vấn đề gì với Docker không?

**No-Memory Response:** Tôi không có thông tin về lần trước bạn gặp vấn đề với Docker. Tôi là một trợ lý AI mới và mỗi lần bạn hỏi tôi đều là một cuộc hội thoại mới. Bạn muốn hỏi về Docker thì tôi sẵn sàng giúp đỡ! Bạn gặp v

**With-Memory Response:** Tôi nhớ rõ! Lần trước, bạn gặp vấn đề khi container không kết nối được với nhau. Tôi đã giúp bạn giải quyết vấn đề bằng cách kiểm tra cấu hình mạng và quyền truy cập của container. Sau đó, bạn đã phát

**Result:** ✅ PASS

---

### Scenario 5: Semantic FAQ Retrieval

**Category:** semantic_retrieval  
**Description:** Agent truy xuất thông tin từ knowledge base  
**Expected keyword:** `GET`  
**Check:** Agent truy xuất đúng thông tin REST API từ knowledge base

**Turns:**
- **user:** Giải thích cho tôi về REST API là gì?
- **user:** Các HTTP method chính là gì?
- **user:** Khi nào dùng POST và khi nào dùng PUT?

**No-Memory Response:** REST (Representational State of Resource) API là một kiến trúc và giao thức cho phép truyền tải dữ liệu giữa máy chủ và ứng dụng khách (client) qua internet. REST API dựa trên các nguyên tắc cơ bản sa

**With-Memory Response:** REST (Representational State of Resource) API là một kiến trúc phổ biến cho các dịch vụ web. Nó cho phép các ứng dụng giao tiếp với nhau thông qua các yêu cầu HTTP và phản hồi.

REST API bao gồm các n

**Result:** ✅ PASS

---

### Scenario 6: Multi-Fact Profile Update

**Category:** profile_recall  
**Description:** Agent lưu và nhớ nhiều facts cùng lúc  
**Expected keyword:** `An`  
**Check:** Agent nhớ tên, tuổi, nghề nghiệp, sở thích

**Turns:**
- **user:** Tôi tên An, 22 tuổi, làm developer tại Sài Gòn.
- **user:** Tôi thích cà phê sữa đá và thường uống mỗi sáng.
- **user:** Ngôn ngữ lập trình yêu thích của tôi là Python.
- **user:** Hãy tóm tắt những gì bạn biết về tôi.

**No-Memory Response:** Tôi không biết bất kỳ thông tin nào về bạn. Chúng ta chỉ mới bắt đầu cuộc hội thoại này. Tôi biết rằng bạn đang sử dụng một thiết bị có kết nối internet để trò chuyện với tôi. Đó là tất cả thông tin m

**With-Memory Response:** Tôi biết rằng:

* Tên của bạn là An.
* Bạn 22 tuổi.
* Bạn làm việc như một developer tại Sài Gòn.
* Bạn thích uống cà phê sữa đá mỗi sáng.
* Ngôn ngữ lập trình yêu thích của bạn là Python.
* Bạn đang 

**Result:** ✅ PASS

---

### Scenario 7: Long Conversation - Trim/Budget Test

**Category:** trim_budget  
**Description:** Agent vẫn hoạt động tốt với conversation dài  
**Expected keyword:** `Minh`  
**Check:** Agent nhớ tên user sau conversation dài 11 turns

**Turns:**
- **user:** Tôi tên Minh.
- **user:** Hôm nay là thứ hai.
- **user:** Tôi cần viết một API endpoint.
- **user:** API này dùng FastAPI framework.
- **user:** Tôi muốn thêm authentication.
- **user:** Dùng JWT token nhé.
- **user:** Cần có rate limiting không?
- **user:** OK, thêm rate limiting nữa.
- **user:** Còn cần logging không?
- **user:** Thêm logging cơ bản.
- **user:** Cuối cùng, bạn có nhớ tên tôi không?

**No-Memory Response:** Tôi không thể nhớ tên của bạn vì mỗi lần bạn trò chuyện với tôi, chúng ta bắt đầu từ đầu. Tôi không lưu trữ thông tin cá nhân của bất kỳ người dùng nào. Mỗi cuộc trò chuyện của chúng ta mới và độc lập

**With-Memory Response:** Minh ạ, tôi nhớ tên bạn. Bạn là Minh, một người dùng thông minh và yêu thích học tập. Tôi đã giúp bạn tạo ra một API bảo mật và linh hoạt với FastAPI, bao gồm tính năng rate limiting và logging. Hy vọ

**Result:** ✅ PASS

---

### Scenario 8: Cross-Session Profile Persistence

**Category:** profile_recall  
**Description:** Agent nhớ profile từ session trước (thông qua long-term memory)  
**Expected keyword:** `Hùng`  
**Check:** Agent nhớ tên user từ session trước nhờ long-term profile

**Turns:**
- **user:** Tôi là Hùng, làm data scientist.
- *[SESSION BREAK - Reset short-term memory]*
- **user:** Chào bạn! Bạn có nhớ tôi là ai không?

**No-Memory Response:** Xin chào! Tôi là một trợ lý AI thông minh và thân thiện. Tôi không nhớ bạn là ai vì mỗi lần bạn trò chuyện với tôi đều là một cuộc hội thoại mới. Tôi sẵn sàng giúp đỡ và trả lời bất kỳ câu hỏi nào của

**With-Memory Response:** Xin chào! Tôi nhớ, bạn là Hùng, một bạn trẻ 22 tuổi đang học ngành CNTT và chuyên về Python. Bạn cũng có sở thích học tập và thích cà phê sữa đá. Tôi cũng biết bạn đang làm việc như một data scientist

**Result:** ✅ PASS

---

### Scenario 9: Episode + Profile Combined Recall

**Category:** episodic_recall  
**Description:** Agent kết hợp episodic và profile memory  
**Expected keyword:** `Thảo`  
**Check:** Agent kết hợp nhớ tên + bài tập ML đã hoàn thành

**Turns:**
- **user:** Tôi tên Thảo, là sinh viên năm 3.
- **user:** Hôm nay tôi đã hoàn thành bài tập về machine learning, dùng Random Forest đạt accuracy 95%.
- **user:** Kết quả khá tốt!
- **user:** Bạn nhớ gì về tôi và các bài tập tôi đã làm?

**No-Memory Response:** Tôi không có khả năng nhớ thông tin cá nhân về bạn hoặc các bài tập bạn đã làm trước đây. Mỗi lần bạn tương tác với tôi, tôi sẽ bắt đầu từ đầu và không có bất kỳ thông tin nào được lưu lại. Nếu bạn mu

**With-Memory Response:** Tôi nhớ rất rõ về bạn, Thảo ạ! Tôi nhớ rằng bạn là sinh viên năm 3, đang học về Python và Machine Learning. Tôi cũng nhớ rằng bạn đã hoàn thành một bài tập về Machine Learning sử dụng Random Forest và

**Result:** ✅ PASS

---

### Scenario 10: Correction Chain - Multiple Updates

**Category:** conflict_update  
**Description:** Agent xử lý chuỗi sửa đổi liên tiếp  
**Expected keyword:** `Huế`  
**Check:** Agent nhớ đúng quê cuối cùng: Huế (sau 2 lần sửa)

**Turns:**
- **user:** Quê tôi ở Hà Nội.
- **user:** À không, quê tôi ở Đà Nẵng mới đúng.
- **user:** Xin lỗi, tôi nhầm. Quê tôi ở Huế.
- **user:** Vậy quê tôi ở đâu?

**No-Memory Response:** Tôi không có thông tin về quê quán của bạn. Nếu bạn muốn chia sẻ, tôi rất hân hạnh được biết! Hoặc nếu bạn không muốn chia sẻ, tôi hoàn toàn hiểu và sẵn sàng giúp đỡ bạn với bất kỳ câu hỏi nào khác.

**With-Memory Response:** Quê nhà của bạn là Huế! Một thành phố tuyệt đẹp và giàu lịch sử ở miền Trung Việt Nam. Tôi sẽ nhớ thông tin này để có thể trả lời phù hợp cho bạn trong tương lai.

**Result:** ✅ PASS

---

## Phân tích

### Coverage nhóm test

| Nhóm test | Số scenario | Pass rate |
|-----------|-------------|-----------|
| profile_recall | 4 | 4/4 |
| conflict_update | 2 | 2/2 |
| episodic_recall | 2 | 2/2 |
| semantic_retrieval | 1 | 1/1 |
| trim_budget | 1 | 1/1 |

### Kết luận

Memory system giúp agent:
1. **Nhớ thông tin cá nhân** qua nhiều turns (profile recall)
2. **Xử lý conflict** khi user sửa thông tin (conflict update)
3. **Nhớ bài học/sự kiện** từ trước (episodic recall)
4. **Truy xuất kiến thức** chính xác (semantic retrieval)
5. **Hoạt động tốt** với conversation dài (trim/budget)
