# AloBaNghe — Technical Architecture & Technology PoC Specification v1.0
**Ngày:** 18/12/2026 | **Trạng thái:** Design hypothesis; NOT implemented/benchmarked | **Platform:** Native Android (proposed)
Phạm vi: offline-first accessible live caption, speaker role, audio source capability. Nguồn chính thức REF-01..11 tại `sources/technical-references.md`.

## 1. Architecture decisions and constraints
| ADR | Recommendation | Alternatives / reason | Status |
|---|---|---|---|
| ADR-01 | Kotlin + Jetpack Compose, native | Flutter/React Native: có thể làm UI nhưng cần native audio & inference; native giảm bridge | proposed |
| ADR-02 | minSdk 29 (Android 10) candidate; targetSdk current Play requirement at build | minSdk thấp hơn cần nghiên cứu; target device evidence quyết định | proposed |
| ADR-03 | Adapter-based offline Vietnamese ASR | Android built-in baseline; cloud future opt-in; no hidden fallback | pending PoC-01 |
| ADR-04 | Speaker verification on-device vs owner voice embedding | diarization alone không xác định owner; unknown default large | pending PoC-02 |
| ADR-05 | Separate Direct / ExternalCall / FutureOwnVoIP source adapters | không giả định Android thu VoIP third party | pending PoC-03 |
| ADR-06 | No server/account for direct MVP A | cloud service only separately scoped; avoid data egress | proposed |
| ADR-07 | No LLM in live transcript pipeline | fidelity > polished prose; deterministic normalization only if safe | proposed |
| ADR-08 | Foreground-only MVP A; explicit continuation only after PoC | service lifecycle mic rules and interruption | proposed |
| ADR-09 | Session transcript memory-only; protected opt-in embedding | persistent history deferred | proposed |
| ADR-10 | Release-specific compatibility tuple + evidence | no unsupported marketing, expiry/version invalidation | proposed |

All ADRs are design proposals, not founder decisions. No codebase in workspace; no tested SDK versions or actual model artifacts.

## 2. System context and components
```mermaid
flowchart TD
  Mic["Direct microphone"] --> Source["AudioSource Adapter"]
  App["Third-party app audio (verified only)"] --> Source
  Own["Own VoIP RX/TX (future)"] --> Source
  Source --> Pre["Audio preprocessing + bounded PCM buffer + VAD"]
  Pre --> ASR["Vietnamese ASR adapter"]
  Pre --> SV["Speaker verifier / provenance"]
  ASR --> Conv["Conversation assembler"]
  SV --> Conv
  Conv --> UI["Accessible Compose conversation UI"]
  Caps["Capability gate and permission monitor"] --> Source
  Setup["Family Setup and model manager"] --> ASR
  Vault["Encrypted local speaker profile"] --> SV
  Conv --> Mem["RAM-only session transcript"]
```
No new network backend for MVP A. Capability and permission checks run before source start and during session. External call adapter disabled unless supported tuple and valid user consent, does not bypass audio restrictions. UI observes state rather than directly calling audio hardware.

## 3. Repository proposal
```text
AloBaNghe/
  app/                          # APK & navigation / app composition
  core/audio/                   # AudioSource, PCM, route / silence monitor, VAD
  core/session/                 # lifecycle, segment assembler, policies
  core/permissions/
  core/security/                # key management, profile encryption
  core/settings/                # DataStore
  engine/asr-api/               # provider-neutral contract
  engine/asr-native/            # Android SpeechRecognizer baseline (own lifecycle)
  engine/asr-sherpa/            # candidate; adapter selected after PoC
  engine/asr-whisper/           # candidate; optional after benchmark
  engine/speaker/               # embedding verification
  engine/model-manager/
  feature/home/
  feature/conversation/
  feature/family-setup/
  feature/call-support/
  feature/settings/
  benchmark/                    # fixtures, evaluation, device evidence
  docs/                         # four specs, ledgers, sources
  tools/
```
Start lean; modules may be packages initially, split when build/test isolation demands. Kotlin Coroutines/Flow, view model/UDF, Gradle Kotlin DSL, Java/Kotlin compatible JNI/NDK as engine requires. DI via simple constructor injection initially or Hilt if needed. DataStore only non-sensitive prefs; encrypted profile in app-private storage (Keystore-backed AEAD); Room unnecessary for memory-only MVP. No exact dependency version pinned prior to PoC; generate lock/version catalog once verified.

## 4. Data and interfaces (illustrative contract, refine after PoC)
```kotlin
enum class SourceKind { MIC, VERIFIED_PLAYBACK, VERIFIED_ACOUSTIC, OWN_RX, OWN_TX }
enum class SpeakerRole { OWNER, OTHER, UNKNOWN }
enum class SessionState { READY, STARTING, LISTENING, STOPPING, STOPPED, INTERRUPTED, ERROR }
data class AudioChunk(
    val sessionId: String, val seq: Long, val timestampMs: Long,
    val sampleRateHz: Int, val channels: Int, val pcm16: ShortArray,
    val source: SourceKind
)
data class TranscriptSegment(
    val sessionId: String, val segmentId: String,
    val startMs: Long, val endMs: Long?, val revision: Long,
    val text: String, val isFinal: Boolean, val speakerRole: SpeakerRole,
    val source: SourceKind, val uncertain: Boolean
)
interface AudioSource {
    suspend fun start(): kotlinx.coroutines.flow.Flow<AudioChunk>
    suspend fun stop()
}
interface AsrEngine {
    val capabilities: AsrCapabilities
    suspend fun prepare()
    fun recognize(audio: kotlinx.coroutines.flow.Flow<AudioChunk>):
        kotlinx.coroutines.flow.Flow<RecognitionEvent>
    suspend fun close()
}
interface SpeakerClassifier {
    suspend fun classify(segmentAudio: ShortArray, sampleRateHz: Int): SpeakerDecision
}
```
Illustrative only; concrete types AsrCapabilities, RecognitionEvent and SpeakerDecision to define in implementation slice. Native recognizer may own audio capture and may not accept PCM input: baseline adapter is separate session provider, not force-fitting AudioChunk. Capability flags distinguish streaming vs segment final, acceptsExternalPcm, language, local/offline. User UI must never claim true streaming when provider returns only endpointed results. Input format candidate: mono PCM16 at 16 kHz if model requires; resample device rate once using verified implementation. Sample timestamps monotonic, sequence and frames validated; no unbounded queues. AudioChunk raw array lifetime controlled, no logging.

Recognition events: status, partial, final, error, optional confidence only if engine produces meaningful calibrated score. ConversationAssembler indexed by (sessionId,segmentId), monotonic revision, finalized once, rejects stale/late events across sessions; finalize may replace tentative speaker role; no rewrites of stable final content. On uncertainty default UNKNOWN; role policy can be deterministically unit-tested without model.

Model metadata: modelId, version, source, sha256, sizeBytes, runtimeVersion, language, inputFormat, license, provenance, streaming flag. Verify checksum/license before install; download to temp, atomic move after verification, rollback known-good; no silent auto-download in listening session. Profile metadata: profileId, modelId/version, created time, consent revision, encrypted embedding; model change => re-enroll or UNKNOWN if incompatible; delete key/data/caches, exclude profile from backup and logs.

Capability record: deviceModel, buildFingerprint/OS, app package/version, source mode, route (speaker/earpiece/Bluetooth/USB), voice/video, consent method, audio signal verified, transcript verified, UI coexistence, no call degradation, policy reviewed, result, evidence URI(local), test date. On tuple change invalidate. Do not request broad package visibility; manual selection or minimal targeted visibility only if needed and reviewed.

## 5. Audio/inference pipeline
1. Permission + explicit user action -> acquire Source. Detect errors/silenced capture via callbacks and signal/duration checks; distinction silence vs blocked sometimes uncertain, label accordingly.
2. Native capture via AudioRecord if compatible; dedicated coroutine/native worker; bounded channels; backpressure or explicit gap instead of silent loss. Device-dependent noise suppression optional, benchmark effect on speech (not always improvement).
3. Resample/normalize PCM; VAD detects start/end; maintain bounded pre-roll to avoid clipped onset (e.g. 200–400ms starting hypothesis). Endpointed ASR segmentation choose max duration/overlap based on measured latency; dedup text using time boundaries, not heuristic destructive text rewrite.
4. ASR Vietnamese partial streaming when supported or final on VAD slices. Punctuation if output supports; deterministic spacing only, retain negation and digits; do not “fix” medication/sums via LLM.
5. Parallel speaker verification with sufficient segment length; score calibrated using positive/negative samples; uncertain, noisy, overlapping or short => UNKNOWN. Enrollment optional; no profile => unknown. Own-call RX/TX provenance if actually separate; external mixed audio no assumed identity. Do not infer true names from voice.
6. Monotonic event merge -> UI state. Partial updates coalesced to prevent flicker; final stable. Avoid main-thread blocking native inference and avoid simultaneous engines competing memory.
7. Stop/interrupt release AudioRecord/coroutines/native sessions, bound final flush timeout, wipe buffers and profile cache use after deletion. No capture on reboot/background without user action. UI signal states tied to verified input.

## 6. Android call feasibility and release gates
### 6.1 Official boundary
- REF-01: AudioPlaybackCapture requires capture-permitted audio usage (media/game/unknown), policy and consent; voice communication usage not covered by arbitrary playback capture. MediaProjection grants scoped consent, not universal VoIP output access.
- REF-02: capture sharing can yield silence; call audio TX/RX protected/privileged. VOICE_COMMUNICATION is not remote downlink access. No privileged-system API assumption, rooting, hidden API, remote call recording workaround.
- REF-03: Google Play prohibits using Accessibility API for remote call recording or bypass. Accessibility capability does not grant permission for this use. Do not scrape system captions or automate UI to circumvent controls.
- REF-04: native Live Caption on selected devices may handle Vietnamese and calls, but some calling apps unavailable; guide only, no assumption remote-caption API or unified AloBaNghe display.
- REF-07/11: background microphone/projection permissions and foreground-service rules apply; explicit start while eligible and notification if required, stop on revoked consent.

### 6.2 Integration options
| Mode | Scope | Feasibility status | Decision |
|---|---|---|---|
| Direct capture | supported app audio with proper usage/policy + consent | unverified for three target apps | PoC only |
| Same-device acoustic | speaker + shared mic, no route interference | unverified | PoC only; likely device dependent |
| Two-device acoustic | other device on speaker; AloBaNghe phone mic | plausible direct mode, not app integration | evaluate UX fallback |
| Native Live Caption | device's system feature | device-specific; not AloBaNghe transcript API | guided fallback only |
| Official SDK/OEM | permission/platform agreement | no integration confirmed | explore official partnership |
| Own AloBaNghe VoIP | controllable RX/TX | architecturally possible, requires service and parties | deferred, separate scope |

### 6.3 Compatibility matrix — starting evidence (not a result)
| App | Direct audio | Same device acoustic | System caption guide | Voice/video / routes | Gate |
|---|---|---|---|---|---|
| Zalo | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | OPEN |
| Facebook Messenger | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | OPEN |
| Viber | NOT_TESTED | NOT_TESTED | NOT_TESTED | NOT_TESTED | OPEN |

Each row expands to tuples of physical device + OS/build + app version + route + call type. No generic YES from API docs. UI can say “Chưa kiểm tra” or “Chưa hỗ trợ” with guide; don't present false live captions. Verify receiver can still hear/speak, speaker routing unchanged, third-party call remains active; overlay/multi-window if necessary and legally allowed: validate visible caption, no hidden capture, user ability to stop, permission UX. No assumption overlays always work.

## 7. PoC plan (gates before substantial development)
### PoC-01 — Vietnamese ASR
**Goal:** select default local engine based on measured accuracy and rendering latency.
Candidates: Android SpeechRecognizer baseline (device-dependent and not continuous; validate on-device support), Sherpa-ONNX Vietnamese 30M INT8 (REF-05 offline transducer), Vietnamese Zipformer 2025-04-20 variants, PhoWhisper Base/Small through compatible native runtime (REF-09/10). Do not claim 30M model is true streaming; test VAD+segmentation vs true streaming candidate if available. Verify license, model input, quantization, library ABI, redistributability, conversion and model integrity.
- Build a small consented evaluation dataset; proposed ≥1,000 labelled utterances (Bắc/Trung/Nam, age ranges, quiet/household/noisy, short/long, examples with negation, phone numbers, money, names, code-switching). Split train/tune vs held-out by speakers; don't use test results to tune. Use common fixture when comparing engines. If small PoC dataset, report limitations and expand before release.
- WER=(substitution+deletion+insertion)/reference tokens; specify Vietnamese whitespace-token/syllable-vs-word rule, Unicode NFC, punctuation/case scoring. CER including diacritics, critical entity exact-match, false text on silence.
- First meaningful partial (speech start → substantive partial; p50/p95, N/A for endpointed mode); final after actual end → final p95; endpointed delay and buffer loss separately. Measure real-time factor (compute duration / audio duration), 120 min reliability, peak RSS/PSS, thermal and battery on device (baseline screen/brightness noted), storage.
- Proposed goals as intent (quiet WER ≤8%; household ≤15%; p95 partial ≤1s if streaming; p95 final ≤1.5s; offline 100% fixture sessions; 120min continuous). Benchmark not promise. If candidates miss gate, propose revised target with owner or select alternatives; don't lower silently.
**Exit evidence:** CSV by utterance/device/engine; configs/version/checksums, latency plots, logs, WER/CER, error slices, recommendation and owner acceptance. Nothing executed yet.

### PoC-02 — Speaker verification/priority
**Goal:** reliably avoid misclassifying others as owner.
- Try Sherpa-ONNX speaker embeddings (REF-06) and candidate alternatives only after license/compatibility review.
- Enrollment optional; compare held-out owner segments, impostor (family similar voices), unknown, short/noisy/overlapping/TV clips, owner with changed or weak voice. Calibration and final test separated by speaker/session. Include direct and acoustic speakerphone modes if allowed. Evaluate latency and compute alongside ASR.
- Report confusion matrix OWNER/OTHER/UNKNOWN, owner precision/recall, other→owner false acceptance, unknown rate and observed UI render errors. Use denominator all true other segments and separate report unknown. Primary risk metric: other rendered small ≤1% proposed; no hiding if uncertain. For small samples, report count and uncertainty, don't claim rare-error target validated. Candidate evaluate ≥20 owners with ≥20 held-out self and nonowner segments each, consented; ensure diversity and expand when needed.
- Test delete profile, invalid/incompatible model, enrollment skipped, interruption, and stale classifier events => safe large. For reliable separate RX/TX path skip inference only if provenance proved.
**Exit evidence:** labelled test results, threshold/calibration, per-condition rates, decision go/adjust/unknown fallback; owner approves acceptable trade-off. No benchmark run.

### PoC-03 — Android VoIP compatibility
**Goal:** validate each requested channel, per configuration, not just routing API compatibility.
- Device candidates: owner's actual hardware first, plus representative Samsung/Xiaomi/OPPO/Vivo/Pixel and older/midrange Android versions subject to access. Record exact model/build/app version and permissions. No devices supplied yet.
- For each Zalo/Messenger/Viber: incoming/outgoing voice and video; speakerphone/earpiece/Bluetooth where supported, foreground UI/switch/multi-window, permission deny/revoked, rotation, mute/unmute, stop caption, route change, 5–15min session and interruption. Use consented two-party test calls, scripted distinct phrases, clear expected remote vs owner tokens.
- Test legal public API direct capture if permitted, acoustic simultaneous mic if permitted, system caption guide (check Vietnamese + specific app, no extraction). Verify audio signal not silent and source is correct; compare transcript with scripted words; check call quality/both directions, privacy prompts, audio indicator and stop. If audio missing/blocked, record as such; no root or workaround.
- Evidence: `device_id, os_build, app, version, direction, call_type, route, method, consent, signal, remote_ASR, speaker_role, coexistence, call_ok, stop_ok, policy_ok, status, evidence_path`. Mask personal info; do not collect real private calls. Status PASS only if valid method, end-to-end user-visible remote text, role, no broken call, stop/revocation and policy all pass. Partial (guide only) not integrated PASS. NOT_TESTED distinct from FAIL.
**Exit:** signed supported tuples, limitations, fallback and business decision. If no compatible tuple, release B blocked; architecture review native guidance/own VoIP/partnership; owner decides launch scope. Do not remove REQ-006 silently.

### PoC-04 — Accessibility and usability
**Goal:** test Home/Conversation with deterministic transcript fixtures and later live mic. Compose previews for font scales, widths, themes and rotation; real Touch/TalkBack on device. SCR-02/03, settings/errors/call blocked. Run tasks with 5–8 target users formative then expand for acceptance; age/vision/hearing and phone familiarity varied, do not collect unnecessary medical data; informed consent. Track self-start after setup, reading comprehension, errors, independent pause/stop/font change, interview feedback. See UI specs UX-G01..08. Do not simulate target user feedback. 
**Exit:** screenshot/semantics/real user test evidence, accessible release blockers fixed and thresholds accepted.

## 8. Security, privacy, error and operational controls
- Permissions: RECORD_AUDIO at runtime after explanation. Manifest services minimum; mediaProjection/mic foreground service only if used, compliant targetSDK and while-in-use. Display capture state + stop, revoke immediately. No accessibility service for capture. Network permission only if model download or optional features need it.
- No credentials/cloud key bundled. Download HTTPS from approved origin, checksum verified, model version / license manifest. Threat: malicious artifact -> reject. SBOM/dependency scanning before release.
- Profile optional; protect ciphertext with Android Keystore-backed key, app-private, backup exclusion; delete logical+cache when user requests. No claim forensic erase of flash. If decryption/key invalid, fallback no-profile rather than crash.
- PCM and transcript bounded memory. Proposed full session retention only up to tested memory bound; communicate oldest depletion. No content in analytics/crash logs; use counts/durations/version/error codes, local logs by default. Benchmark recordings only with participant consent, separate dataset storage and documented retention.
- If app process dies, no mic resumed or transcript persisted. App in background: MVP A stops; if continuation needed new slice with OS policy review. No recording during calls without legitimate explicit permission and informed participants. Not medical or emergency advice; important words verify with speaker.
- Target SDK, Play declarations, data safety/privacy policy and model licensing check at actual release. No current legal/medical compliance certification.

## 9. Test strategy and implementation gates
| Layer | Examples | Evidence |
|---|---|---|
| Unit | segment merge, stale event, UNKNOWN policy, size constraints, format, consent state | deterministic fixtures, JUnit |
| Component | mock/audio-file ASR adapters, VAD pre-roll, model failure, delete cache | test results + selected outputs |
| Instrumented | AudioRecord permission/revoke/route, foreground lifecycle, Compose semantics/font layout | real device Android test |
| AI eval | WER/CER/critical words, speaker confusion, RTF/latency | labelled held-out set, configs, runs |
| Integration | call compatibility matrix, projection revoked, no call degradation | physical devices and call tests |
| Usability | target users, reading, controls, accessibility | observation and screenshot evidence |
| Security | no content persistence/egress, invalid model SHA, backup, log review | artifact and network inspection |

No Gradle project available yet, so commands such as `./gradlew test`, lint, connectedAndroidTest are proposed future checks, NOT executed or guaranteed names. Before slice ready, create actual build and verification commands, stable oracle, fixtures and evidence paths; run readiness lint and verify; record blocked status if unavailable. See `slices.json`.

## 10. Implementation ordering / decision gates
| Slice | Outcome | Prerequisite/gate |
|---|---|---|
| S-01 | Confirm baseline and capture device/user decisions | Owner review |
| S-02 | PoC-01 engine | Consent/samples/devices; actual benchmark |
| S-03 | PoC-02 role classifier | calibration and threshold |
| S-04 | PoC-03 external calls | public APIs/policy, tests; independent early |
| S-05 | PoC-04 UI fixture and usability | accessible oracle and owner/device decision |
| S-06 | Direct vertical slice | ASR+UI+speaker gates, confirmed requirements |
| S-07 | Setup/privacy/offline/session hardening | S-06 verified/accepted |
| S-08 | Verified external call path | S-04 accepted + S-07; only supported tuples |
| S-09 | Release validation | owner decides first release scope; no unverified claims |

All planned, none ready/verified. Run structured validation and owner approval; source docs are not implementation evidence. Open questions Q-01..07 in ledger.
