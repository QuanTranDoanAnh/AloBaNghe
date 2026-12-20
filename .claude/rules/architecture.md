# Architecture

Derived from `docs/architecture.md` (current baseline),
`docs/AloBaNghe_04_Technical_Architecture_and_Technology_PoC_Specification_v1.0.md`
(narrative + `ADR-01..10`), and `docs/AloBaNghe_05_Technology_PoC_Specification_v1.1.md`
§2.

## Decision status

`ADR-01..10` are **engineering proposals, not decisions** — spec 04 says so explicitly and
`docs/architecture.md` repeats it. There is no ADR ledger file. The confirmed decisions are
`DEC-01`, `DEC-02`, `DEC-03`, `DEC-07`, `DEC-08`, `DEC-12`, `DEC-13`. `DEC-05`, `DEC-06` and
`DEC-10` are `proposed`. `DEC-04`, `DEC-09` and `DEC-11` are `superseded` (by `DEC-08`,
`DEC-13` and `DEC-12` respectively). A new architectural decision is recorded as `DEC-14` in
`docs/decisions.json` — never as `ADR-11`.

## Module and package structure

**One Gradle app module (`:app`)** with package seams inside it. Multi-module split is
deferred until it is measured to be necessary.

Current: `vn.alobanghe.poc` (fixture `MainActivity`) and `vn.alobanghe.poc.core`
(`PresentationPolicy`). `applicationId` / namespace `vn.alobanghe.poc` is **provisional**
and separate from any future product identifier.

Planned seams, to be created only when the owning slice is approved:

| Package | Responsibility | Slice |
|---|---|---|
| `feature/conversation` | Caption display, Compose view state | S-06 |
| `core/conversation` | Speaker presentation policy (exists today as `core/`) | S-03 / S-06 |
| `core/audio` | Bounded PCM buffering, VAD — **debug research harness only** until a readiness decision | S-06 |
| `engine/asr` | ASR adapter behind an interface | S-02 / S-06 |
| `engine/speaker` | Speaker classifier adapter | S-03 |
| `core/session` | Session lifecycle, segment/revision assembly | S-06 / S-07 |
| `feature/setup` | Family Setup, font, model, enrollment | S-07 |

## Runtime boundary

- `AudioRecord` is owned by the **source adapter**, never by UI or by an engine.
- Flow: source adapter → VAD → bounded PCM → ASR worker + classifier worker → assembler
  keyed by `sessionId` / `segmentId` / `revision` → Compose view state.
- `AndroidSpeechRecognizer` (`ASR-A0`) **owns its own microphone and cannot consume shared
  PCM**. Do not model it as if it could.
- Cancellation must propagate end to end and **native resources must be released**.
- No backend, no account, no cloud fallback in the proposed direct mode. App-local
  metadata only; transcript is volatile; no audio storage by default.

## Canonical enums — match these names exactly

```
SpeakerRole   { OWNER, OTHER, UNKNOWN }
SessionState  { READY, STARTING, LISTENING, STOPPING, STOPPED, INTERRUPTED, ERROR }
SourceKind    { MIC, VERIFIED_PLAYBACK, VERIFIED_ACOUSTIC, OWN_RX, OWN_TX }
```

UI also surfaces `SETUP_REQUIRED`, `PROCESSING`, `NOT_SUPPORTED` (spec 02 §4).
Call support status: `VERIFIED_NATIVE_CAPTURE` / `VERIFIED_ACOUSTIC` /
`SYSTEM_CAPTION_ONLY` / `NOT_SUPPORTED` / `NOT_TESTED`.
Speaker display outcome: `LARGE` / `SMALL` / `HIDDEN` / `MISSING`.

`TranscriptSegment` fields: `sessionId, segmentId, startMs, endMs, revision, text,
isFinal, speakerRole, source, uncertain`.

## Failure semantics

Permission denied or revoked, silent source, audio gap, missing model, overload, invalid
profile → an **explicit user-visible state**. Unknown speaker renders large. Nothing is
hidden under uncertainty. There is **no automatic substitution** with a guess or with a
cloud service. Versioned artefact/hash manifest; never raw data in a log.

## Pinned toolchain — do not bump

| Component | Pin | Where |
|---|---|---|
| Gradle wrapper | **8.14.9** | `gradle/wrapper/gradle-wrapper.properties` (`distributionSha256Sum` pinned) |
| Android Gradle Plugin | **8.13.2** | `gradle/libs.versions.toml` |
| Kotlin + Compose plugin | **2.3.21** | `gradle/libs.versions.toml` |
| Compose BOM | **2025.03.01** | `gradle/libs.versions.toml` |
| Activity Compose | **1.10.1** | `gradle/libs.versions.toml` |
| JUnit | **4.13.2** | `gradle/libs.versions.toml` |
| compileSdk / targetSdk | **35** | `app/build.gradle.kts` |
| minSdk | **29** | `app/build.gradle.kts` |
| JDK / JVM toolchain | **17** | `app/build.gradle.kts` |
| Build-Tools | **35.0.0** | SDK |

These are a conservative selection for an API 35 prototype — **not** a Play release target.
`android-37.0`, `build-tools 36.0.0` and the NDK are installed on this machine; their
presence is **not** permission to adopt them. AGP 8.13 requires Gradle ≥ 8.13 and JDK 17, and
`tools/android_check.py` enforces Gradle **≥ 8.14.9 and < 9.0.0**. AGP 8.13.2 specifically is the
minimum patch bundling R8 8.13.19, which Kotlin 2.3 requires — do not drop to 8.13.0.
**Gradle 9 / AGP 9 are out of scope** pending a separate compatibility assessment (`DEC-12`).

**No version change, no new dependency, and no new module without a recorded decision.**
All pins live in the version catalog; declare them there, never inline in a build script.
The wrapper is generated from an official Gradle distribution with its SHA256 verified;
no wrapper JAR is ever vendored blind.
