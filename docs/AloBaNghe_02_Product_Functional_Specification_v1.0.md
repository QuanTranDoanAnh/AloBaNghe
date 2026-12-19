# AloBaNghe — Product Functional Specification v1.0
**Ngày:** 18/12/2026 | **Trạng thái:** Draft for owner review | **Nền tảng:** Android
Canonical requirement IDs, basis, priority, status and acceptance oracle: `requirements.json`. Tài liệu này là view chi tiết; thay đổi requirement phải cập nhật ledger, không sửa ngầm tiêu chí.

## 1. Actors and permissions
| Actor | Quyền/khả năng |
|---|---|
| Primary User (chủ máy) | Bắt đầu/dừng, xem hội thoại, chỉnh chữ, chọn chế độ, xóa mẫu giọng, thiết lập quyền |
| Family Helper | Hỗ trợ trên điện thoại với sự đồng ý của chủ máy; không có quyền truy cập từ xa hay tài khoản riêng |
| Conversation Participant | Nói trực tiếp hoặc từ kênh gọi; được thông báo nhận dạng lời nói |
| Android OS / third-party call app | Cấp/thu hồi quyền, cung cấp audio nếu được phép; app không điều khiển trái phép |
| ASR / speaker engine | Xử lý trong phạm vi phiên; không phải user và không tự khởi động mic |

## 2. Feature catalog
| ID | Capability | Priority | Status/scope |
|---|---|---|---|
| REQ-001 | Android, tiếng Việt, thương hiệu AloBaNghe | P0 | confirmed |
| REQ-002 | Hội thoại trực tiếp: capture và nhận dạng lời nói | P0 | confirmed |
| REQ-003 | Trình bày dễ đọc/điều khiển cho người lớn tuổi | P0 | confirmed |
| REQ-004 | Người đối diện hiển thị nổi bật chữ lớn | P0 | confirmed |
| REQ-005 | Lời chủ máy nhỏ hơn tương đối | P0 | confirmed |
| REQ-006 | Caption giọng đầu xa trên Zalo/Messenger/Viber | P0 | confirmed intent; feasibility unresolved |
| REQ-007 | Phân loại và Unknown fail-safe | P0 | proposed |
| REQ-008 | Continuous session, partial/final, scroll lock | P0 | proposed |
| REQ-009 | Family Setup & optional enrollment | P0 | proposed |
| REQ-010 | Privacy, no persistent history/audio default | P0 | proposed |
| REQ-011 | Permission/model readiness and recovery | P0 | proposed |
| REQ-012 | Offline core | P0 | proposed |
| REQ-013 | Capability matrix, enable only verified | P0 | proposed |
| REQ-014 | Call unsupported fallback and no bypass | P0 | proposed |
| REQ-015 | Session lifecycle and visible state | P0 | proposed |
| REQ-016 | ASR fidelity, latency and critical words evaluation | P0 | proposed |
| REQ-017 | Accessibility acceptance incl. TalkBack | P0 | proposed |
| REQ-018 | Explicit enrollment deletion, not required | P0 | proposed |
| REQ-019 | Quick reply/TTS | P2 | deferred proposal |
| REQ-020 | Own VoIP call | P1 | deferred proposal |

P0 không đồng nghĩa tính năng đã khả thi; REQ-006 cần gate quyết định release. Từng release chỉ PASS khi phạm vi và tiêu chí đã duyệt.

## 3. Functional flows and acceptance
### UC-01 — First run / Family Setup (REQ-009..012,017,018)
**Precondition:** mới cài ứng dụng hoặc chủ máy vào Cài đặt. Không bắt buộc account.
1. Welcome tiếng Việt, giải thích chức năng và giới hạn: chỉ trợ năng, không bảo đảm chép đúng mọi lời.
2. Chọn cỡ chữ thử trên câu mẫu; bật nền tương phản cao nếu muốn.
3. Giải thích mic trước khi Android yêu cầu quyền. Nếu từ chối: không capture; nút hướng dẫn cấp quyền hoặc quay lại, không lặp prompt vô hạn.
4. Kiểm tra ASR model đã có; nếu cần tải, thông báo kích thước thực tế và Wi-Fi, tiến độ, retry/cancel, kiểm tra integrity. Nếu thiếu model thì không tuyên bố sẵn sàng offline.
5. Đăng ký giọng chủ máy (tùy chọn): đồng ý, đọc vài câu, đánh giá độ dài/chất lượng; nếu lỗi cho thử lại/bỏ qua. Mẫu giọng không đủ tin cậy => không dùng để thu nhỏ lời nói.
6. Test microphone + hội thoại mẫu; hiển thị sẵn sàng nghe trực tiếp và trạng thái cuộc gọi riêng.
**Acceptance:** AC-009,011,012,018. Sau setup, người dùng có thể bắt đầu qua 1 nút. Bỏ qua enrol không làm app mất chức năng STT.

### UC-02 — Live face-to-face (REQ-001..005,007,008,015,016)
**Precondition:** permission, engine ready; người dùng chủ động bắt đầu.
- Home > Nghe trực tiếp. Khởi tạo Session ID và source=MIC. Android audio capture và indicator rõ; “Đang nghe” chỉ khi capture active.
- VAD phát hiện lời; ASR tạo partial rồi final (engine endpointed chỉ final/đang xử lý; không fake partial). Không tạo text nếu chỉ có im lặng. Mô hình ít chắc chắn có thể đánh dấu “Chưa nghe rõ” hoặc giữ text cùng dấu nghi ngờ, không tự bịa.
- Đối chiếu speaker embedding theo segment; OWNER chỉ khi bằng chứng đủ theo ngưỡng đã benchmark. OTHER/UNKNOWN chữ lớn. Khi chưa xác định, partial ưu tiên chữ lớn; chỉ final được giảm cỡ với OWNER tin cậy. Overlap/giọng không đủ dài => UNKNOWN.
- Render theo time/sequence; partial chỉ thay đổi cùng segmentId; final ghi một lần; không duplicate, reorder, mất dấu tiếng Việt hoặc đổi câu cũ do retry.
- Khi user cuộn lên, pause auto-scroll, tiếp tục capture và hiện nút “Về lời mới nhất”. Không làm mất nội dung chỉ vì có câu mới; giới hạn buffer minh bạch.
- Dừng: ngắt capture ngay; flush phần audio đã nhận trong giới hạn timeout; không bắt đầu ghi lại tự động; hiển thị trạng thái dừng và transcript tạm trong phiên. Quay về Home/kết thúc xóa theo REQ-010.
**Acceptance:** AC-002,003,004,005,007,008,015,016; interruption và stop idempotency phải test.

### UC-03 — Speaker preference & uncertainty (REQ-004,005,007,018)
| Input classification | Render | Rule |
|---|---|---|
| OWNER_CONFIRMED | Cỡ chữ phụ, căn phải/nhãn Tôi | Chỉ nếu confidence/reliability đạt policy đã hiệu chuẩn |
| OTHER | Chữ lớn, căn trái/Người đối diện | Không đoán tên/quan hệ |
| UNKNOWN (no enrollment, overlap, low quality/score) | Chữ lớn, nhãn tùy chọn “Chưa rõ người nói” | Không ẩn, không tô chữ xám mờ |
- Bật thiết lập “Hiện lời của tôi” mặc định ON. Nếu tắt, chỉ ẩn đoạn owner đã xác định chắc chắn; không ẩn unknown. Khuyến nghị MVP giữ ON, tùy chọn ẩn chỉ sau thử nghiệm.
- Xóa mẫu giọng trong cài đặt có xác nhận đơn giản; classifier không tiếp tục dùng mẫu cache. Mẫu có thể đăng ký lại. Giọng bị cảm/khàn có thể tăng UNKNOWN; không ép đăng ký lại giữa phiên.
- Không dùng speaker verification để xác thực danh tính thật hoặc quyền truy cập.

### UC-04 — Calls (REQ-006,013,014)
1. Home > Nghe cuộc gọi: hiển thị Zalo, Messenger, Viber và trạng thái hỗ trợ chính xác: VERIFIED_NATIVE_CAPTURE / VERIFIED_ACOUSTIC / SYSTEM_CAPTION_ONLY / NOT_SUPPORTED / NOT_TESTED.
2. Hướng dẫn bật phương thức được phép trên tổ hợp đã xác minh, giải thích trạng thái microphone/playback. Không yêu cầu quyền projection nếu chưa cần; nếu cần thì người dùng đồng ý trực tiếp. Không khởi chạy/cuộc gọi hộ, không dùng Accessibility Service để thu audio.
3. Nếu playback capture chính thức truy cập được remote audio: xác định REMOTE theo provenance đã kiểm chứng; không giả định mọi playback là remote; chỉ capture nguồn được chọn, không lấy thông báo/media ngoài cuộc gọi. Nếu luồng riêng của own VoIP (deferred), provenance RX/TX trực tiếp.
4. Acoustic capture nếu trên thiết bị đã xác minh: nhận cả tiếng loa và lời chủ máy qua mic, phân loại như UC-03. Nếu speakerphone hoặc mic bị xung đột, báo “Không nhận được âm thanh cuộc gọi”; không làm micro/loa của cuộc gọi mất chức năng.
5. Khi không khả dụng, hướng dẫn Live Caption nếu thiết bị/tiếng Việt/cuộc gọi thực tế hỗ trợ hoặc hỗ trợ bằng thiết bị thứ hai (nghe loa ngoài). Không nhập phụ đề hệ thống vào AloBaNghe như thể có API. Không khẳng định app call đã tích hợp chỉ vì có nút hướng dẫn.
6. Caption UI độc lập với nút Hang up/mute của third party; các nút chỉ có nếu có API chính thức/own call. Hiển thị dừng caption không đồng nghĩa dừng cuộc gọi.
**Acceptance:** AC-006,013,014. Với một kênh chưa được gate PASS, kết quả đúng là blocked/unsupported và release gate còn mở. Mọi tổ hợp hỗ trợ chỉ sau PoC có evidence.

### UC-05 — Stop, interruption, source error/recovery (REQ-010,011,015)
- Khi bấm dừng, revoke mic, audio routing change, app đi background theo chính sách, OS interrupt, projection revoked hoặc engine crash: capture stop/close đúng vòng đời, indicator cập nhật, không tự khởi động capture sau crash/reboot.
- Nếu background continuation được thiết kế và permission hợp lệ, chỉ foreground service user-initiated, thông báo dừng rõ; không được tự bật nền. MVP A ưu tiên foreground.
- Buffer đầy: giới hạn queue; ngừng/Xuất cảnh báo mất đoạn, không im lặng giả kết quả hoàn chỉnh. Model unavailable: đưa về trạng thái setup; không tự chuyển cloud.
- End session: hủy các job, release native resources, xóa RAM/session files, không có audio persist mặc định. Android process bị kill: không phục hồi transcript nhạy cảm từ disk; home trạng thái idle.
- Nhắc trên onboarding rằng nội dung quan trọng (số, thuốc, giao dịch) cần xác nhận lại, không auto sửa hoặc tóm tắt.

## 4. State model
| State | Valid entry | Main UI | Transition/exit |
|---|---|---|---|
| SETUP_REQUIRED | model/permission chưa đủ | Cần thiết lập | READY hoặc vẫn blocked |
| READY | model + mic sẵn sàng | Bắt đầu nghe | STARTING |
| STARTING | user action | Đang chuẩn bị… | LISTENING / ERROR |
| LISTENING | audio available | Đang nghe, caption | PROCESSING (segment), STOPPING, INTERRUPTED |
| PROCESSING | xử lý đoạn audio | Đang nhận dạng… | LISTENING, STOPPING, ERROR |
| INTERRUPTED | route/revoke/OS | Không nghe được + hướng dẫn | READY chỉ bằng user action |
| STOPPING | user stop/interrupt | Đang dừng… | STOPPED; time cap |
| STOPPED | capture đã dừng | Đã dừng nghe, xem lại | READY/new session hoặc Home |
| ERROR | không thể xử lý | Lỗi dễ hiểu + retry | READY/SETUP_REQUIRED |
| NOT_SUPPORTED | external call gate false | Không hỗ trợ trên máy này | fallback guide / Home |

Session state và segment state riêng; recognition có thể xử lý trong LISTENING song song. Không để UI “đang nghe” nếu mic bị silenced; lỗi phân biệt permission vs signal nhỏ khi đủ evidence, không chẩn đoán “mic bị che” một cách chắc chắn.

## 5. Data & privacy functional rules
| Entity | Scope | Retention đề xuất |
|---|---|---|
| Preferences (text size, theme, showOwner) | app local | tới khi người dùng reset |
| Model manifest, model file | app local | tải/xóa chủ động, checksum, version |
| Speaker profile (embedding, revision) | encrypted app-private | opt-in; xóa bất kỳ lúc nào, không backup ngoài thiết bị mặc định |
| Audio PCM buffer | RAM bounded | trong phiên; xóa khi flush/stop |
| Transcript segments | temporary in RAM | trong phiên/đọc sau stop đến khi rời phiên hoặc app bị terminate |
| Capability matrix | local versioned | evidence per build/device/OS/app/route; stale => not tested |
| Diagnostic logs | minimal non-content local | không raw audio, transcript, embedding; review trước chia sẻ |

No network transmission of voice in offline MVP. Cloud provider (future only) requires explicit consent, validated contract, deletion policy and security review; không fallback im lặng. Không huấn luyện từ dữ liệu người dùng mặc định; phải được người nói đồng ý nếu thu benchmark.

## 6. Acceptance matrix and failure cases
| Test case | Setup and stimulus | Oracle | Trace |
|---|---|---|---|
| FT-01 | App sẵn sàng, mở Home, bấm Nghe trực tiếp | Đang nghe đúng trạng thái; transcript tiếng Việt | AC-001/002/015 |
| FT-02 | Owner đã enrol, remote nói và owner đáp | Other chữ lớn, owner chữ phụ khi đủ tin cậy | AC-004/005/007 |
| FT-03 | Không enrol / overlapping voices / ambiguous score | Unknown chữ lớn, không ẩn | AC-007/018 |
| FT-04 | Partial sửa 2 lần, final đến | Chỉ 1 segment final, không nhảy thứ tự | AC-008 |
| FT-05 | Cuộn lên khi người khác nói | View giữ vị trí, nút Về lời mới nhất; không mất câu | AC-008 |
| FT-06 | Permission denied hoặc revoked | Không audio capture; thông báo có hành động | AC-011/015 |
| FT-07 | Airplane mode, model sẵn sàng | Live STT; không network | AC-012 |
| FT-08 | Bấm dừng hai lần + process restart | Không capture lại; không lưu transcript | AC-010/015 |
| FT-09 | Call app/version chưa test | Không caption giả; chỉ guide phù hợp | AC-013/014 |
| FT-10 | Từng nền tảng trên tổ hợp verified | Nhận đúng giọng remote, cuộc gọi không bị hỏng, evidence | AC-006/013 |
| FT-11 | Mic bị silenced hoặc projection revoked | Báo gián đoạn; không giả “đang nghe”; release resource | AC-014/015 |
| FT-12 | Cỡ chữ lớn nhất, font scale hệ thống, TalkBack & landscape | Không clipping/overlap; nút start/stop reachable | AC-003/017 |
| FT-13 | Số, tên riêng, từ phủ định, im lặng | Không rewrite bằng LLM; report error/missing, đo metric | AC-016 |
| FT-14 | Delete profile rồi nói | Profile/cache không còn, unknown chữ lớn | AC-018 |

Đây là test design, chưa thực thi. Ngưỡng định lượng và sample size được xác nhận qua PoC trước hard gate. Đặc tả kỹ thuật nêu test methodology; thiết kế UI nêu visual oracle.

## 7. Deferred features
REQ-019 TTS quick reply: chỉ sau khi user xác nhận nhu cầu; text-to-speech không tự gửi tin, không đọc nội dung nhạy cảm khi chưa yêu cầu.
REQ-020 Own VoIP call: cần discovery về đối phương cài app, sign-in, consent, call signaling, security và interoperability; không thay thế ngầm Zalo/Messenger/Viber.

## 8. Release checklist
- Product owner: chốt phạm vi release, KPI, supported-device list.
- Engineering: PoC-01..04, no-bypass policy, model licenses/integrity, concurrency, offline, lifecycle tests.
- QA: functional matrix, explicit adverse cases, traceability; accessibility user tests và evidence.
- Không tuyên bố “hỗ trợ nghe cuộc gọi” nếu chỉ có guide hệ thống hoặc chưa kiểm thử.
- Không gắn nhãn đạt requirement khi chưa chạy test thực tế. Blocked issue có chủ sở hữu, quyết định, phương án tiếp theo và bằng chứng.
