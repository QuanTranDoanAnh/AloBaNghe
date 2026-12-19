# AloBaNghe — Product Intent Specification v1.0
**Phiên bản:** 1.0 | **Ngày:** 18/12/2026 | **Trạng thái:** Draft for owner review | **Phạm vi:** Android

> Không nghe rõ, vẫn hiểu nhau. (Slogan đề xuất, chưa kiểm tra nhãn hiệu.)
> Tên: AloBaNghe — “A lô, ba nghe” / “A lô, bà nghe”.

## 1. Purpose & product vision
AloBaNghe là ứng dụng trợ năng giao tiếp tiếng Việt, chuyển lời nói thành văn bản dễ đọc trên smartphone nhằm giúp người cao tuổi và người suy giảm thính lực tham gia giao tiếp hằng ngày. Ứng dụng ưu tiên lời của người đối diện; lời chủ máy vẫn có thể được trình bày nhỏ hơn tương đối, giúp người đọc tập trung mà không mất ngữ cảnh. Hướng tới cả hội thoại trực tiếp và cuộc gọi Zalo, Facebook Messenger, Viber trong giới hạn truy cập âm thanh được phép và được kiểm chứng.

**North Star (đề xuất):** Người dùng tự đọc được và hiểu đúng nội dung người đối diện mà không cần con cháu thao tác hộ trong phiên giao tiếp.

AloBaNghe là công cụ hỗ trợ, không phải máy trợ thính, thiết bị y khoa, phương thức cấp cứu hoặc công cụ đảm bảo nội dung chính xác tuyệt đối. Không tự viết lại lời người nói, không tự suy diễn thông tin bị thiếu.

## 2. Evidence and authority
- Chủ sản phẩm xác nhận trực tiếp tên, Android, STT tiếng Việt, đối tượng người cao tuổi/vấn đề về tai và thị lực, ưu tiên chữ lớn cho người đối diện, chữ nhỏ hơn cho chủ máy, và mục tiêu nghe cuộc gọi ba nền tảng. Xem `sources/owner-conversation.md`, nguồn S01; REQ-001..006.
- Các yêu cầu offline, không đăng nhập, mẫu giọng, Fail-safe, không lưu mặc định, KPI, stack, giao diện chi tiết là đề xuất kỹ thuật/sản phẩm (S02). Không coi là đã được nghiệm thu.
- Người dùng yêu cầu bước tiếp theo, cho phép soạn bốn tài liệu; chưa xác nhận kiến trúc hay KPI (S03).
- Chứng cứ kỹ thuật REF-01..11 trong `sources/technical-references.md` xác định các giới hạn, không chứng minh chạy thực tế.
- Không có mã nguồn, prototype native, model, thiết bị hay kết quả khảo sát người dùng được cung cấp.

## 3. Personas & jobs-to-be-done (giả thuyết cần kiểm chứng)
| Persona | Bối cảnh | Job-to-be-done | Rào cản |
|---|---|---|---|
| P01 — Bà nội/ngoại | Sinh hoạt gia đình, ít quen smartphone | Chạm một nút và đọc câu con cháu vừa nói | Chữ nhỏ, nhiều bước, khó nhận biết trạng thái |
| P02 — Người cao tuổi dùng video/voice call | Trao đổi từ xa | Theo dõi lời bên kia khi nghe không rõ | Phụ thuộc thiết bị, audio routing, chuyển app |
| P03 — Người suy giảm thính lực | Giao tiếp ở nhà, cửa hàng, nơi làm việc | Theo dõi nội dung chính và xem lại câu vừa qua | Nhiều người, tiếng ồn, thời gian trễ |
| P04 — Người thân/người chăm sóc | Thiết lập điện thoại | Cài đặt font, mẫu giọng, model; kiểm tra hỗ trợ | Không có thời gian hỗ trợ mỗi phiên |

Không mặc định mọi người cao tuổi đều gặp vấn đề giống nhau. Khảo sát theo khả năng nhìn, nghe, thao tác, ngôn ngữ, loại máy, bối cảnh thực tế; chưa có kết quả phỏng vấn.

## 4. Product principles
1. Accessibility-first: chữ và controls dễ đọc/chạm; không dựa riêng màu sắc; không yêu cầu gesture phức tạp. Đây là nguyên tắc release-gate cho cả onboarding và lỗi.
2. Conversation-first: lời người đối diện ưu tiên; bản gốc trung thực; không tóm tắt thay lời.
3. Simplicity-first: sau thiết lập, tối đa một hành động bắt đầu nghe trực tiếp (mục tiêu).
4. Fail-safe: khi chưa đủ bằng chứng xác định giọng chủ máy, hiển thị như người đối diện; không che/thu nhỏ câu còn nghi ngờ.
5. Privacy-first: thu chỉ khi người dùng chủ động; mặc định không ghi audio hay giữ lịch sử lâu dài; mẫu giọng tùy chọn được bảo vệ/xóa; thông báo người tham gia. Cloud chỉ nếu thật sự được thêm, người dùng đồng ý.
6. Device-aware: không quảng cáo hỗ trợ Zalo/Messenger/Viber nếu chưa có evidence đúng thiết bị, OS, bản app, tuyến audio và policy hợp lệ.
7. Inclusive: hỗ trợ người dùng không muốn/không thể đọc câu mẫu; chế độ mọi người chữ lớn nếu chưa có mẫu.

## 5. User journey (proposed)
| Journey | Trigger | Success | Requirement |
|---|---|---|---|
| J01 Thiết lập ban đầu | Người thân mở app lần đầu | Chọn chữ, cấp quyền, model sẵn sàng; mẫu giọng có thể bỏ qua | REQ-009,010,011,012 |
| J02 Nghe hội thoại | Chạm Nghe trực tiếp | Từng lượt lời hiển thị liên tục, đúng thứ tự, không mất chữ | REQ-001..005,007,008 |
| J03 Đọc câu vừa qua | Cuộn lên | Không bị kéo xuống lúc đọc, có lối quay về câu mới | REQ-008 |
| J04 Nghe cuộc gọi | Chạm Nghe cuộc gọi | Thông báo rõ cách khả dụng; trên tổ hợp đã xác minh có caption | REQ-006,013,014 |
| J05 Khắc phục lỗi | Quyền mic bị từ chối, model lỗi, audio bị chặn | Hướng dẫn đơn giản, không giả làm đang nghe, có cách quay lại | REQ-011,014,015 |
| J06 Kết thúc | Bấm Dừng | Mic dừng; người dùng có thể đọc câu mới nhất trong phiên; dữ liệu không lưu mặc định | REQ-010,015 |

## 6. Scope & release strategy
### Tracked release-blocking intent
REQ-001..005: Android, tiếng Việt trực tiếp, đối tượng & thao tác trợ năng, ưu tiên lời đối diện, chữ chủ máy nhỏ hơn. Phân loại chính xác là mục tiêu; khi không chắc thì ưu tiên hiển thị chữ lớn (REQ-007, đề xuất).

### MVP A — hội thoại trực tiếp (đề xuất)
- Chuyển tiếng Việt gần thời gian thực, một nút bắt đầu/dừng, nghe liên tục, partial/final rõ, tự cuộn và xem lại.
- Cỡ chữ dễ điều chỉnh, tương phản cao, TalkBack và xoay màn hình, không nhấp nháy hay phụ thuộc màu.
- Speaker verification tùy chọn; fallback an toàn nếu chưa có mẫu giọng/không chắc.
- Offline sau khi model đã cài đặt, không tài khoản, không lịch sử mặc định; Family Setup, chẩn đoán nguồn âm thanh.
- Hiển thị khả năng gọi điện theo máy; không bật giả tính năng thu âm nếu chưa xác nhận.

### MVP B — nghe cuộc gọi (điều kiện)
REQ-006 là **ý định bắt buộc ở cấp sản phẩm**, không bị tự ý loại bỏ. Phát triển và công bố từng phương thức Zalo/Messenger/Viber sau PoC-03 và policy review. Nếu không có phương thức phù hợp, báo GATE BLOCKED; đề xuất tính năng native Live Caption (không tích hợp nội dung) hoặc AloBaNghe Call riêng, xin chủ sản phẩm quyết định trước khi thay thế yêu cầu. Nếu chủ sản phẩm yêu cầu call caption bắt buộc trong bản phát hành đầu, MVP A chỉ được coi là prototype/nội bộ, không được tuyên bố hoàn thành MVP thương mại.

### Ngoài phạm vi MVP A
Tự động biên tập bằng LLM, chatbot, phiên âm file ghi âm, voice keyboard, nhận diện tên thật nhiều người, dịch thuật, quảng cáo, cloud account, TTS trả lời, phát hiện âm thanh an toàn sinh mạng. AloBaNghe Call (VoIP hai bên) là hướng mới, chưa được chốt.

## 7. Outcomes & measurement (targets proposed)
| Outcome | Thước đo | Ngưỡng mục tiêu | Điều kiện |
|---|---|---|---|
| Hiểu lời đối diện | Câu hỏi comprehension đúng | ≥95% | Kịch bản hội thoại thường ngày, câu hỏi không gợi ý; mẫu đủ và phân nhóm |
| Không bỏ sót | Đoạn other/unknown bị render nhỏ | ≤1% | Gán nhãn người nói độc lập, kiểm tra thực tế |
| Đọc dễ | Người dùng tự bắt đầu nghe | ≥95% | Sau Family Setup, không hướng dẫn lúc thử |
| Phản hồi nhanh | First meaningful partial p95 | ≤1s true streaming | Chỉ dùng nếu engine thực sự streaming; endpointed mode đo riêng |
| Hoàn thiện câu | Final latency p95 sau cuối lời nói | ≤1.5s | Đề xuất; hiệu chỉnh sau PoC |
| Chất lượng | WER quiet ≤8%, household ≤15% | Target, không phải kết quả | WER tokenization thống nhất; báo CER, giọng vùng miền, số/từ phủ định |
| Offline | Core session hoàn thành ở airplane mode | 100% ca chuẩn | Model đã tải; không truyền âm thanh |
| Độ ổn định | Phiên nghe liên tục | ≥120 phút | Thiết bị tham chiếu, monitor pin/RAM/thermal |

Thiết lập baseline trước khi chốt mục tiêu; số liệu không đại diện dân số nếu chỉ thử mẫu nhỏ. Đánh giá cả chất lượng nội dung và trải nghiệm, không tuyên bố KPI đạt trước khi có log và báo cáo.

## 8. Risks, dependencies, decisions
| Risk | Impact | Handling |
|---|---|---|
| Android/OEM/VoIP hạn chế capture | Critical | PoC-03 sớm; không bypass; ma trận tương thích; quyết định release |
| Giọng người cao tuổi thay đổi, ồn, trùng lặp | High | Unknown chữ lớn; benchmark speaker và ASR; cho phép bỏ mẫu |
| Caption sai số/từ phủ định | High | Không tự sửa nghĩa; nhắc xác nhận thông tin quan trọng; không quảng cáo độ chính xác tuyệt đối |
| Thiếu model phù hợp hoặc quá nặng | High | Benchmark trên máy thực; chọn engine theo evidence |
| Quyền riêng tư (audio, giọng mẫu) | High | Minimize, protected local storage, clear consent, delete, không tự gửi cloud |
| UI tưởng đơn giản nhưng khó dùng | High | Test với người cao tuổi có thị lực/thính lực đa dạng, sửa UI |
| Tên thương hiệu | Medium | Chưa xác minh nhãn hiệu/Play Store |

## 9. Decision log summary
- Confirmed: tên và product intent REQ-001..006, theo lời chủ sản phẩm.
- Proposed: offline-first, release split, enrollment, display defaults, stack, privacy policy, KPI, supported Android minimum (chi tiết ledger).
- Open P0: phải có thoại ba nền tảng trong bản đầu hay cho phép MVP A? Thiết bị tham chiếu thực tế? Ngưỡng chấp nhận speaker/ASR và fallback? Xem `questions.json`.
- Product owner phê duyệt scope và tiêu chí sau PoC; engineering lead chịu trách nhiệm evidence, QA và accessibility representative đánh giá với người dùng thực.

## 10. Definition of next milestone
Hoàn thành bốn baseline specs v1.0, structural traceability pass, review quyết định. Sau đó tiến hành discovery/PoC nhỏ, chưa phát hành app hoặc tuyên bố tương thích. Entry point cho Codex: `README.md`, `docs/requirements.json`, `docs/slices.json`, văn bản đặc tả tương ứng.
