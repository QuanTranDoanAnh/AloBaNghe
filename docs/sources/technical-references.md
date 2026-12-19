# Technical references — checked 2026-12-18
Nguồn kỹ thuật công khai, dùng để thiết lập giới hạn và ứng viên PoC, không phải bằng chứng chạy trên thiết bị.

- REF-01 Android Developers, Capture video and audio playback: https://developer.android.com/media/platform/av-capture — playback capture cần loại usage được hỗ trợ, consent và capture policy; không đồng nghĩa truy cập audio mọi VoIP.
- REF-02 Android Developers, Sharing audio input: https://developer.android.com/media/platform/sharing-audio-input — cạnh tranh microphone, quyền đặc biệt đối với luồng cuộc gọi, khả năng nhận tín hiệu im lặng.
- REF-03 Google Play Console, Permissions and APIs that Access Sensitive Information: https://support.google.com/googleplay/android-developer/answer/16558241 — không dùng Accessibility API cho remote call audio recording hay bypass bảo mật.
- REF-04 Google Accessibility, Live Caption: https://support.google.com/accessibility/answer/9350862 — tiếng Việt trên một số điện thoại tương thích; có phụ đề cuộc gọi nhưng một số app không hỗ trợ; không suy ra có API để lấy captions ra ứng dụng riêng.
- REF-05 Sherpa-ONNX, Offline Transducer Models: https://k2-fsa.github.io/sherpa/onnx/pretrained_models/offline-transducer/zipformer-transducer-models.html — ứng viên Vietnamese Zipformer 30M INT8 và Zipformer vi 2025-04-20. Mô hình offline transducer; VAD + phân đoạn không đồng nghĩa true streaming.
- REF-06 Sherpa-ONNX, Speaker Identification: https://k2-fsa.github.io/sherpa/onnx/speaker-identification/ — mô hình và ví dụ Android, chưa đánh giá chính xác trên dân số mục tiêu.
- REF-07 Android Developers, Foreground service types: https://developer.android.com/about/versions/14/changes/fgs-types-required — microphone foreground service chịu quyền while-in-use, hạn chế khởi tạo từ background.
- REF-08 Android Developers, Accessibility in Compose: https://developer.android.com/develop/ui/compose/accessibility — nguyên tắc semantics và trợ năng cần được kiểm tra trên app thực.
- REF-09 PhoWhisper: https://huggingface.co/vinai/PhoWhisper-base và https://huggingface.co/vinai/PhoWhisper-small — ứng viên benchmark; phải xác minh format, conversion, giấy phép và hiệu năng.
- REF-10 whisper.cpp: https://github.com/ggml-org/whisper.cpp — ứng viên native runtime; chưa chốt tích hợp.
- REF-11 Android MediaProjection: https://developer.android.com/media/grow/media-projection — consent và vòng đời projection; không tự cấp quyền thu mọi loại audio.

## Bổ sung cho v1.1 — nguồn kiểm tra 18/12/2026
- REF-12 vivo Việt Nam Y04 specifications: https://www.vivo.com/vn/products/param/y04?id=9565 — T7225, CPU 8 nhân, RAM 4/6 GB LPDDR4X, 64/128 GB eMMC 5.1, LCD 1600×720 6,74", 5500 mAh (typ), trang thông số ghi Android 14 / Funtouch OS 14. Chủ sản phẩm báo máy đang chạy Funtouch OS 15; chưa xác minh bản cập nhật, không thay thế thông tin chủ máy.
- REF-13 Android SpeechRecognizer API: https://developer.android.com/reference/android/speech/SpeechRecognizer — default recognizer có thể dùng máy chủ và không được thiết kế continuous; on-device availability/support/download tùy máy/dịch vụ/ngôn ngữ. Baseline chỉ tạo on-device recognizer nếu có và không tự fallback cloud.
- REF-14 Sherpa Android: https://k2-fsa.github.io/sherpa/onnx/android/build-sherpa-onnx.html — build theo ABI; phải ghi ro.product.cpu.abilist trên máy thật.
- REF-15 Upstream Zipformer 30M: https://huggingface.co/hynt/Zipformer-30M-RNNT-6000h — model card ghi CC BY-NC-ND 4.0; không đưa vào default/release hoặc tải/convert/redistribute mặc định. Nếu có quyền phù hợp từ chủ mô hình mới xem xét.
- REF-16 Upstream Zipformer 2025: https://huggingface.co/zzasdf/viet_iter3_pseudo_label — model metadata Apache-2.0 nhưng card rất ít chi tiết; phải kiểm tra artifact chain, training data provenance/terms, NOTICE và quyền phân phối file int8.
- REF-17 PhoWhisper Tiny/Base: https://huggingface.co/vinai/PhoWhisper-tiny và https://huggingface.co/vinai/PhoWhisper-base — card BSD-3-Clause, cần kiểm tra conversion, exact artifact license/attribution, model/input, quantization; Small card cùng license nhưng nặng hơn/điều kiện access.
- REF-18 AGP 8.9 release notes: https://developer.android.com/build/releases/agp-8-9-0-release-notes — API 35 max, Gradle 8.11.1, JDK17. Pin prototype toolchain AGP 8.9.2/Kotlin 2.1.20/Compose compiler plugin cùng Kotlin. Không phải lựa chọn latest hay Play Store target policy.
- REF-19 Kotlin/AGP compatibility: https://developer.android.com/build/kotlin-support ; Compose compiler setup: https://developer.android.com/develop/ui/compose/setup-compose-dependencies-and-compiler .
- REF-20 Activity 1.10.1: https://developer.android.com/jetpack/androidx/releases/activity ; Compose BOM 2025.03.01: https://mvnrepository.com/artifact/androidx.compose/compose-bom/2025.03.01 (artifact trên Google Maven, kiểm chứng resolution lúc build).
- REF-21 Whisper tiny multilingual: https://huggingface.co/openai/whisper-tiny — model card Apache-2.0; runtime whisper.cpp REF-10; không dùng tiny.en.
