# AloBaNghe — Accessibility & UI/UX Design Specification v1.0
**Ngày:** 18/12/2026 | **Trạng thái:** Proposed design baseline | **Traces:** REQ-003..005,007..009,011,013..015,017,018
Thiết kế dành cho người Việt cao tuổi có thính lực hoặc thị lực hạn chế. Không sao chép giao diện ứng dụng khác. Wireframes là text schematic, không phải pixel-final hoặc màn hình đã chạy.

## 1. Design policy (release-blocking for accessibility)
- Dùng chữ rõ ràng, ít icon khó hiểu, icon kèm nhãn tiếng Việt; lựa chọn không dựa riêng màu. Nội dung chính là transcript.
- Main user journey chỉ có Home và Conversation; Family Setup dành cho người hỗ trợ, mọi phần setup vẫn phải accessible.
- Bắt đầu nghe trực tiếp bằng một chạm từ Home khi đã setup đầy đủ. Nút dừng luôn nhìn thấy; không bắt người đọc đóng popup hoặc thực hiện gesture nhiều ngón.
- Duy trì sự chú ý vào lời đối diện; owner là ngữ cảnh phụ, không làm chữ chủ máy quá nhỏ; không được thu nhỏ nội dung uncertain.
- Không làm nhấp nháy text, tránh animation trang trí, tránh thay đổi layout gây mất vị trí đọc. Giữ màn hình sáng khi nghe ở foreground; tôn trọng quyền và trạng thái hệ thống.
- Không quảng cáo, chatbot, feed, điểm thưởng, account/marketing popup trong phiên.
- Không hiển thị lượng thông tin mà người cao tuổi không cần (engine IDs, confidence %, token, technical error codes); diagnostics dành cho Family Setup.

## 2. Information architecture / screen inventory
| ID | Screen | Primary action | Secondary / entry | Trace |
|---|---|---|---|---|
| SCR-01 | Welcome / initial setup | Bắt đầu thiết lập | bỏ qua enrollment, hướng dẫn | REQ-003,009,011 |
| SCR-02 | Home | NGHE TRỰC TIẾP | NGHE CUỘC GỌI, Cỡ chữ, Cài đặt | REQ-002,003,006 |
| SCR-03 | Conversation | DỪNG NGHE / BẮT ĐẦU NGHE | A−, A+, Về lời mới nhất | REQ-003..005,007,008,015 |
| SCR-04 | Call Support | Chọn ứng dụng gọi | trạng thái/guide phù hợp | REQ-006,013,014 |
| SCR-05 | Call Caption (conditional) | DỪNG HIỂN THỊ CHỮ | route status, font, back | REQ-006,013..015 |
| SCR-06 | Text and contrast settings | Xong | preview/toggle/reset | REQ-003,017 |
| SCR-07 | Family Setup | Kiểm tra microphone/model | setup, mẫu giọng, hỗ trợ | REQ-009,011,012,013,018 |
| SCR-08 | Voice enrollment & deletion | Đọc mẫu / Xóa mẫu | Bỏ qua, đọc lại, quay lại | REQ-007,010,018 |
| SCR-09 | In-context error | Thử lại / Mở hướng dẫn | Dừng/Quay lại | REQ-011,014,015 |
| SCR-10 | Privacy explanation & controls | Đồng ý có hiểu biết / Xóa | không đồng ý, hủy | REQ-010,018 |

Main daily screens: SCR-02 → SCR-03 OR SCR-04 → SCR-05 nếu capability xác minh. SCR-06/07 accessible nhưng không chiếm màn hình đọc. Khi người dùng chọn back trong phiên, hỏi ý rõ ràng “Dừng nghe và quay về?” nếu cần thiết; explicit stop button đơn giản không modal.

## 3. Visual system (proposal subject to user testing)
### 3.1 Typography
| Token | Default | Proposed setting range | Use |
|---|---:|---:|---|
| text.other | 32sp | 24–64sp | OTHER & UNKNOWN (primary) |
| text.owner | 22sp | 20–48sp | OWNER_CONFIRMED (secondary) |
| text.primaryAction | 24sp | system font scaling | Main Start/Stop/Call |
| text.secondaryAction | 20sp | system font scaling | Settings, A+/A− |
| text.status | 18sp | system font scaling | state, source, speaker label |
| text.help | 18sp | system font scaling | short hints/error |

Use Roboto/Noto Sans Vietnamese glyph coverage; Medium/Semibold other, Regular owner; no decorative script or narrow condensed font. Line height ~1.35–1.5x, wrap natural by available width, no ellipsis for transcript, no all-caps body. Allow system font scaling (sp, not hard-coded px; test 100/130/200%); custom font choices and platform scaling must not produce clipping. Other size remains greater than owner whenever both displayed; code should cap minimum owner at readable 20sp and enforce owner < other (e.g., owner=min(preferenceOwner,other−4sp), min 20sp; at other=24sp owner=20sp). At extreme scaling, allow stacked/scrolling controls or adaptive layout rather than shrinking content. Keep critical Start/Stop reachable.

### 3.2 Palette and contrast
| Token | Light | Dark/high contrast | Role |
|---|---|---|---|
| surface.base | #FFFFFF | #111111 | background |
| text.primary | #111827 | #FAFAFA | content |
| surface.other | #EAF2FF | #202D43 | large transcript |
| text.other | #10243D | #FFFFFF | transcript |
| surface.owner | #F1F5F9 | #242424 | owner text |
| text.owner | #263241 | #F5F5F5 | owner |
| action.start | #075985 | #075985 | button + white text |
| action.stop | #B91C1C | #B91C1C | button + white text |
| action.secondary | #166534 | #166534 | call button + white |
| border.focus | #0369A1 | #FDE047 | focus outline |

Target contrast ≥7:1 for transcript/labels; ≥4.5:1 for all critical text and visually distinguish focus/control boundary. Validate actual rendered colors (not just hex list); contrast theme must pass. Status text + icon (“Đang nghe”, “Đã dừng nghe”), never just green/red. Colors above proposed, not evaluated as rendered app.

### 3.3 Spacing, interaction
- Main touch target ≥80dp height (grow for wrapped text). Secondary ≥56dp touch; minimum spacing 8dp; edge touch 16dp margins. Big buttons full-width, no small icon-only button except OS controls; A+/A− labeled “Chữ lớn hơn/nhỏ hơn” for screen reader.
- Content scroll is vertical, keep main action at bottom reachable with one hand. At landscape or extreme font scale, adaptive layout keeps stop reachable without covering transcript.
- Two delivery layouts: portrait default; landscape extends width but constrains overly long text lines (test real reading).
- No timed disappearing action, no swipe-only operations, no button auto-repeat destructive, no sound-only status/toast. Haptics optional and configurable; no vibration for every partial.

## 4. Screen schematics
### SCR-02 — Home (normal)
```text
AloBaNghe
Không nghe rõ, vẫn hiểu nhau.
[ readiness: Sẵn sàng / Cần thiết lập ]

┌─────────────────────────────┐
│           NGHE TRỰC TIẾP    │
│   Nghe người đang nói       │
└─────────────────────────────┘
┌─────────────────────────────┐
│           NGHE CUỘC GỌI     │
│   Kiểm tra hỗ trợ trên máy  │
└─────────────────────────────┘
[ Cỡ chữ ]      [ Cài đặt ]
```
- Nếu model hoặc quyền chưa sẵn sàng, CTA vẫn dẫn đến hướng dẫn; không để nút xám khó hiểu.
- Nếu call chưa hỗ trợ, không gắn logo/nhãn “hỗ trợ” gây hiểu nhầm; button mở trạng thái/guide, không fake active.
- Không hiển thị slogan hoặc subtext nếu làm mất chỗ ở máy/font nhỏ; tên và hành động ưu tiên.

### SCR-03 — Conversation (active)
```text
[ Về trang chủ ]      AloBaNghe
● Đang nghe hội thoại
─────────────────────────────────
Người đối diện
┌───────────────────────────────┐
│ Bà ơi, chiều nay con qua      │
│ nhà thăm bà nhé.              │  32sp default
└───────────────────────────────┘
                      ┌─────────┐
                      │ Tôi     │
                      │ Mấy giờ │  22sp default
                      │ con qua?│
                      └─────────┘
Người đối diện
┌───────────────────────────────┐
│ Khoảng 5 giờ chiều bà nhé.    │
│ Con mua cơm cho bà luôn.      │
└───────────────────────────────┘
─────────────────────────────────
[ A− ]           [ A+ ]
[           DỪNG NGHE          ]
```
- All bubbles width responsive. Owner max ~85% width unless larger phone/font demands full-width; label + alignment (not color alone).
- Partial: plain text with accessible “Đang nhận dạng” indicator near current segment, no blinking cursor; last partial updated at controlled cadence, not appended as new utterance. Final stable. If classification uncertain, large regardless partial/final.
- Unknown: treat as other for size; “Chưa rõ người nói” small-but-legible only where useful, not repeat per token.
- Auto-scroll first visible to bottom only while user follows latest; user scroll upward > threshold disables until tap “Về lời mới nhất (n lời mới)” or returns to bottom. Do not force scroll when user reads history. Use time/grouped segments to reduce clutter, not time on every short word.
- On long session limit, tell users oldest content no longer shown when evicted; never claim full history. Keep scroll focus and reader pointer if feasible.

### SCR-04 — Call support
```text
NGHE CUỘC GỌI
Chọn ứng dụng

[ Zalo — Chưa kiểm tra ]         >
[ Messenger — Không hỗ trợ ]    >
[ Viber — Có hướng dẫn ]         >
[ Quay lại ]
```
Example labels only, not actual compatibility. “Đã kiểm tra” badge only for verified tuple. “Có hướng dẫn” does not mean caption within AloBaNghe. Detail: brief steps, check native captions where available, switch to second-device mode if relevant. User must control call via original app; avoid fake calls.

### SCR-05 — Call captions when verified
```text
Đang hiển thị lời cuộc gọi
Nguồn: [ tên phương thức đã xác minh ]
[ Chữ lớn của bên kia ]
[ Tôi — kích cỡ phụ nếu hợp lệ ]
[ A− ] [ A+ ]
[ DỪNG HIỂN THỊ CHỮ ]
```
No remote call mute/end buttons unless implementation has actual supported call control. State clearly captions stopped but call continues. Multi-window or overlay is not assumed; evaluate supported presentation mode, screen sharing consent, accessibility and policy in PoC-03. If caption cannot coexist visibly with call app, mark end-to-end UX gate failed.

### SCR-06 — Text & contrast
- Preview of OTHER and OWNER with fonts; A−/A+ controls separate profiles only in advanced setup; main conversation A−/A+ adjusts grouped scales and retains priority.
- Theme choice standard/high contrast/dark with plain labels. Default: white/light, high contrast.
- Reset defaults with confirmation. Changes apply immediately without losing transcript/current scroll position.
- No forced font setting below accessibility minimum. Support system text scaling.

### SCR-07/08 — Family Setup & enrollment
- List items: Chữ và nền; Kiểm tra microphone; Kiểm tra mô hình tiếng Việt; Mẫu giọng của tôi; Hỗ trợ cuộc gọi; Quyền riêng tư.
- Enrollment copy: “Nếu muốn, hãy đọc vài câu để ứng dụng nhận biết giọng của bạn. Bạn có thể bỏ qua; mọi lời nói sẽ hiện chữ lớn.”
- Big “ĐỌC MẪU” button; recording indicator; show current prompt. Stop/bỏ qua always available. Result: “Đã lưu mẫu giọng” only after usable profile protected locally; error “Chưa nhận được giọng rõ. Đọc lại hoặc bỏ qua.”
- Delete: “Xóa mẫu giọng? Ứng dụng vẫn có thể nghe và hiện chữ lớn.” Buttons Hủy/Xóa mẫu. Never continue classifying owner with deleted cache.
- Model download: real progress only, exact data size, Wi-Fi recommendation, cancel, retry and readiness. No phantom percentage.

### SCR-09 — Error messages
| Trigger | Message example | Action |
|---|---|---|
| permission denied | Chưa được phép dùng micro. | Mở cài đặt / Quay lại |
| mic silence/no input | Chưa nhận được lời nói rõ. Hãy để điện thoại gần người nói. | Thử lại / Dừng |
| another app audio conflict | Điện thoại đang dùng micro cho cuộc gọi. Chưa thể hiển thị chữ. | Xem hướng dẫn / Dừng |
| engine missing | Chưa có bộ nhận dạng tiếng Việt. | Tải bộ nhận dạng |
| model failure | Chưa mở được bộ nhận dạng. | Thử lại / Kiểm tra |
| call unsupported | Chưa thể nghe cuộc gọi này trên điện thoại của bạn. | Xem cách khác |
| revoked playback consent | Đã dừng chia sẻ âm thanh. | Bắt đầu lại / Quay lại |
| buffer overrun | Có đoạn lời nói chưa nhận được. | Tiếp tục / Dừng |
| stop | Đã dừng nghe. | Bắt đầu lại / Về trang chủ |

Messages short, Vietnamese and actionable; no error code on main screen. Diagnostics separately accessible.

## 5. Accessibility semantics & nonvisual access
- Compose semantics: role/label/stateDescription for controls, merged semantics where helpful, traversal order matching visual hierarchy; TalkBack can reach transcript, font controls and Stop, clear State labels; avoid duplicate icon content descriptions.
- Announce status changes once; do not automatically read every transcript partial through TTS (privacy, feedback into microphone, disruptive). Allow explicit screen-reader navigation; test LiveRegion behavior to avoid constant announcements.
- All controls keyboard/switch accessible; no color-only or sound-only messages. Focus restored after modal/rotation; no trapped focus.
- Respect dark, high contrast and system font scaling. No animation essential to comprehension. Keep button labels visible with 200% scaling.

## 6. Acceptance and usability research
| Gate | Observable success | Evidence |
|---|---|---|
| UX-G01 | Start from Home one tap after setup; stop reachable within viewport | screen recording/test logs (consented) |
| UX-G02 | OTHER/UNKNOWN ≥ owner in priority (strictly larger when distinguishable); ambiguous always large | fixture and screenshot test |
| UX-G03 | 320/360/411/600dp width + portrait/landscape, system 100/130/200%, min/max custom font | no clipping or obscured action, screenshot matrix |
| UX-G04 | Contrast targets, touch bounds | calculated ratios + actual screenshot/accessibility audit |
| UX-G05 | TalkBack and switch/manual navigation | all critical actions reachable, states announced, no duplicate reading loop |
| UX-G06 | History scroll/resume, rotation, reconnect | no forced jump, no duplicate final |
| UX-G07 | Error/revoke/model missing/unsupported | truthful state and clear next action |
| UX-G08 | Real target users understand transcript & self operate | observed task completion, comprehension, interview feedback |

Proposed study: formative 5–8 participants with varied hearing, vision and digital familiarity; then larger acceptance (e.g. ≥20 target users, randomize task order, record participant counts/limitations). Consent and no medical claims. Benchmark self-start and comprehension against intent targets, report counts and intervals, avoid overclaiming. Test with a family helper only during initial setup, not during independent tasks. Observation tasks: open app, start, have a conversation of 3 minutes, scroll back, enlarge text, stop, handle unsupported call. Ask “What did the other person mean?” or repeat critical details, not merely satisfaction. Do not assume standard font sizes work without testing.

## 7. Design handoff & open issues
Deliverables before implementation: Compose design tokens, semantic labels, states fixtures, previews of SCR-02/03/04/06 at extreme font/width, screenshot audit and accessibility test cases. Proposal only; no rendered Android UI was produced or measured in this package. Final color palette, brand mark, target devices and display preferences await owner and user validation. Brand trademark not checked.
