# Privacy and security

Sources: `AGENTS.md` (authoritative), `docs/AloBaNghe_02_Product_Functional_Specification_v1.0.md` §5,
`docs/AloBaNghe_04_Technical_Architecture_and_Technology_PoC_Specification_v1.0.md` §6.1, `docs/AloBaNghe_05_Technology_PoC_Specification_v1.1.md` §8,
`evidence/README.md`. Governing requirements: `REQ-010`, `REQ-011`, `REQ-012`, `REQ-018`
(all `proposed`); `DEC-05` (`proposed`); gate question **`Q-05` is open P0** — offline and
retention policy is not yet owner-confirmed, so nothing may be built that presumes an
answer.

## Offline-first

- Core captioning must work with the model installed and the device in airplane mode
  (`REQ-012`, `AC-012`, `FT-07`, `P01-07`, metric row "Offline").
- **No hidden network fallback** (`ADR-03`). Model unavailable → return to the setup state;
  never silently switch to cloud (`UC-05`).
- `ASR-X2` (cloud recognizer) is **out of Phase A**. No authorized upload exists.
- `ASR-A0` (`Android SpeechRecognizer`) may use the network by default — use
  `isOnDeviceRecognitionAvailable` and `createOnDeviceSpeechRecognizer` (API 31+) only, and
  skip `A0` entirely below SDK 31.
- No account, no backend, no telemetry in the direct mode.

## Audio, transcripts, voice profiles

- **No persistent audio.** PCM buffers are RAM-bounded and wiped at flush and stop.
- **No transcript history by default.** Segments live in RAM for the session only.
- **No background recording in Phase A.** Foreground-only (`ADR-08`); the app captures
  nothing while backgrounded. `Q-07` (background display) is open P1.
- Voice enrollment is **strictly opt-in**. A profile is app-private, Keystore-backed AEAD
  encrypted, excluded from backup, and deletable at any time; deletion purges caches. An
  incompatible model means re-enroll or `UNKNOWN` — never a silent reuse.
- Speaker verification prioritises other-speech display. It is **never** identity
  authentication, access control, or name inference.
- Diagnostic logs carry minimal non-content data, locally. **Never** raw audio, transcript
  text, or embeddings in logs, analytics, or crash reports.
- No training on user data. No medical, diagnostic, or emergency claims anywhere.

## Retention — confirmed policy (`DEC-17`, owner 2026-12-20)

**The app stores data for at most 2 days, then deletes it.** The product serves immediate
conversation; there is no long-storage need. Treat this as a **ceiling, not a floor**.

| Data | Retention |
|---|---|
| Audio PCM | **none** — RAM-only bounded buffer, wiped at flush, stop and process death; never written to disk |
| Transcript segments | **none persisted** — RAM-only, cleared on stop and on backgrounding |
| User-captured content | **≤2 days, auto-deleted** — and no save/export feature ships in Phase A at all |
| Diagnostic logs | **≤2 days**, ≤5 MB cap, non-content only |
| Voice profile | **until the user deletes it** — exception: user-controlled opt-in data (`REQ-018`); deletion purges derived caches synchronously |
| Gate evidence in `evidence/private/` | **≤30 days** after the gate decision, or immediately on consent withdrawal — exception: dev-side, not app storage, kept long enough for gate review |

Zero-retention items are **not** relaxed to 2 days. Reading the ceiling as permission to begin
persisting inverts its intent.

## Permissions and platform boundaries

- `app/src/main/AndroidManifest.xml` has **zero `uses-permission` and zero `service`**, and
  `tools/validate_repo.py` asserts it (invariant 7). **This is still true.** Adding
  `RECORD_AUDIO` requires an approved slice, a decision, **and** a corresponding validator
  update — never one without the others.
- **`RECORD_AUDIO` is declared in `app/src/debug/AndroidManifest.xml` only** (`DEC-19`, owner
  2026-12-23), because `android.speech.SpeechRecognizer` requires it at class level and the
  `ASR-A0` capability probe cannot run without it. It merges into `assembleDebug` and **never
  into a release build** — verified by inspecting both merged manifests. Invariant 12
  allow-lists exactly that one permission in the debug manifest. The probe does **capability
  reads only**: it never calls `startListening`, uses `createOnDeviceSpeechRecognizer`
  exclusively, logs metadata only, and is not on the launcher. **It authorizes no audio
  capture.** The runtime grant is the owner's to give manually on the device.
- `RECORD_AUDIO` is requested at runtime only after an explanation. A microphone or
  mediaProjection foreground service exists only if it is actually used, with capture state
  visible and a working stop. Revocation releases immediately.
- **Never use `AccessibilityService` to capture remote call audio or bypass OS controls.**
  Google Play prohibits it (`REF-03`).
- **No root, no hidden APIs, no privileged-system-API assumption, no permission-grant
  automation.** `adb root`, `adb remount`, `pm grant`, `appops`, `settings put`,
  `screenrecord` and `adb shell input` are denied in `.claude/settings.json`.
- No third-party call capture in Phase A. Zalo / Messenger / Viber compatibility is
  `NOT_TESTED` for every tuple and `G3` is `OPEN`. Never claim or imply support.
- Do not auto-click permission dialogs. Do not install software on anyone else's device.

## Model artefacts and licensing

- **`ASR-X1`** (Sherpa Zipformer vi 30M INT8) is **`EXCLUDED_PENDING_RIGHTS`** — upstream
  CC BY-NC-ND 4.0. Do not convert, redistribute, or use it in a commercial build merely
  because a compiled ONNX exists. A permissive **runtime** licence is not a permissive
  **weights** licence.
- Verify licence, provenance, upstream revision, file list and checksum **before use**, and
  record them in `benchmark/model_candidates.json`.
- Downloads: HTTPS from an approved origin, checksum and licence manifest verified, atomic
  move only after verification, rollback to a known-good artefact, and **no silent
  auto-download during a listening session**.
- Prefer ONNX / safetensors / ggml from a verified source. **Never load untrusted pickle or
  executable model code.**

## Network use by the agent

The only sanctioned network fetches in this repository are the **pinned Gradle 8.14.9
distribution and its published checksum**. `Bash(curl:*)` is `ask`, not denied, solely so
that authorized step is possible; `Bash(wget:*)` is denied. Never fetch a model artefact,
never upload audio, transcripts, embeddings, device profiles, or participant data
anywhere — including to any coding-agent service.

## Git and evidence hygiene

**Never commit:** secrets, API keys, credentials, real recordings, model binaries, profile
embeddings, raw participant logs, device profiles, private benchmark data, or screenshots
containing identifiable content.

- `evidence/private/**` and `.startup/runs/**` are gitignored **and denied to `Read`** in
  `.claude/settings.json`. Write evidence there; do not read it back into context.
- Only redacted aggregates and synthetic data may be checked in.
- Research data needs participant consent, pseudonymous IDs, a documented retention and
  destruction timeline, and PII masking. No real private calls are collected.
- `tools/device_probe.py` is read-only and never emits the serial. It does not capture
  IMEI, accounts, or phone numbers. `--serial` only *selects* an owner-approved device.
  The build fingerprint it records may be sensitive — keep it local and redact before
  sharing.
- No `git push`, no remote, no auto-commit, no deploy.

## Honesty obligations

Do not claim offline operation, device compatibility, call support, or privacy properties
that have not been measured. "No egress" means verified in airplane mode with the pack
installed — not assumed from reading the code.
