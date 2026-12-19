# Nguồn nội bộ: trao đổi định hướng AloBaNghe
Ngày: 2026-12-18 (ngữ cảnh cuộc trao đổi). Chủ sản phẩm: người dùng. Không có repo ứng dụng được cung cấp.

## S01 — Phát biểu trực tiếp của chủ sản phẩm
> Tôi muốn viết phần mềm chuyển đổi voice tiếng Việt sang văn bản trên điện thoại di động Android

> Phần mềm này được thiết kế hỗ trợ người già và người bị bệnh về tai

> Tôi sẽ đặt tên app là AloBaNghe (đọc là "A lô, ba nghe" hoặc "A lô, bà nghe"). Định hướng của app trong thiết kế là cần phải thật đơn giản để người cao tuổi hoặc người có vấn đề về thính lực cũng như thị lực không phải tốt nhất nhưng vẫn có thể sử dụng được dễ dàng (như là bà nội hoặc bà ngoại chúng ta ở nhà có thể sử dụng).
> Vì vậy nội dung speech-to-text cần thể hiện ở cỡ chữ to vừa đủ để dễ nhìn trên mobile smartphone và có sự tập trung vào nội dung giao tiếp theo hướng giọng của người cầm điện thoại / chủ của điện thoại và nội dung của người đó không cần high light (người đó đã có hình dung) nên sẽ hiển thị với chữ nhỏ hơn, nhưng nội dung nói của người đối diện khi giao tiếp cần thể hiện rõ bằng font chữ lớn dễ nhận biết.
> Ứng dụng cần có khả năng lắng nghe trực tiếp giọng đối thoại từ bên ngoài, cũng như qua các kênh voice call gắn với Zalo và Facebook Messenger hoặc Viber.

## S02 — Đề xuất của trợ lý, không phải quyết định đã xác nhận của chủ sản phẩm
Offline-first; giao diện Việt, ít thao tác; Family Setup tùy chọn, xác minh giọng chủ máy; chưa chắc người nói thì chữ lớn; không lưu hội thoại mặc định; Native Android/Kotlin/Compose; multi-source adapter và ASR offline; PoC ASR, speaker, call audio, usability; giữ nội dung lời nói, không tự viết lại bằng LLM; hỗ trợ TalkBack, tương phản cao; kiểm tra tương thích Android/OEM. Tích hợp cuộc gọi là mục tiêu cần xác minh, không phải chức năng đã chứng minh.

## S03 — Chỉ đạo tiếp theo
> Hãy thực hiện bước tiếp theo

Tham chiếu lời đề xuất ngay trước đó: bốn tài liệu Product Intent, Product Functional, Accessibility & UI/UX, Technical Architecture & Technology PoC v1.0. Chỉ đạo này cho phép soạn đặc tả, không tự động chốt tất cả đề xuất, ngưỡng KPI hay khả năng tích hợp.

## S04 — Quyết định trực tiếp của chủ sản phẩm (18/12/2026)
> Tôi chọn phát triển AloBaNghe theo giai đoạn, ưu tiên nghe trực tiếp. Thiết bị tham chiếu: Vivo Y04 Funtouch OS 15. Hãy thực hiện bước Technology PoC Specification chi tiết và chuẩn bị repository phát triển bằng Codex.

Phạm vi giai đoạn A: nghe trực tiếp là ưu tiên. Kênh gọi bên thứ ba vẫn là mục tiêu giai đoạn B, không phải điều kiện để thử nghiệm/phát triển direct trước. Mẫu/biến thể RAM, bản build Android thực tế, ABI và các KPI chưa được đo hoặc xác nhận. Không suy diễn rằng tất cả đề xuất v1.0 đã được duyệt.
