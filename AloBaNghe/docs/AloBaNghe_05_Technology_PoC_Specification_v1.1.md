# AloBaNghe — Technology PoC Specification v1.1
**Date:** 18/12/2026 | **Product decision:** phased, direct first (DEC-08) | **Reference:** vivo Y04, Funtouch OS 15 reported (DEC-09) | **Status:** detailed experiment design, no physical run
This is an addendum to four v1.0 specifications, not a replacement. IDs REQ/AC unchanged. Proposed thresholds are experiment selection hypotheses, not owner-approved acceptance. Technical sources in docs/sources/technical-references.md REF-01..21. Actual fixture/benchmark code and test evidence are in the repository; no model binaries, real speech dataset, APK or device results included.

## 1. Scope and success criteria
Phase A solves face-to-face Vietnamese live caption for older people: simple action, accessible font/contrast, content fidelity; if speaker confidence sufficient classify OWNER smaller, otherwise OTHER/UNKNOWN large. Do not require call captions to pass before direct. Calls retain REQ-006 and Phase B PoC-03; no Zalo/Messenger/Viber capture or unsupported marketing in Phase A.

| Gate | Test evidence | Go criterion | No-Go/blocked action |
|---|---|---|---|
| G0 / PoC-00 | device probe, actual Android build, ABI, physical RAM, free disk, audio / on-device service capabilities | actual Y04 captured; debug APK build/install/launch and fixture screen available | resolve SDK/USB/variant; fallback device does not count as Y04 |
| G1 / PoC-01 | reproducible ASR candidate data, latency, resource, offline, license | candidate meets owner-reviewed quality and device budgets; no audio egress; license approved | compare lightweight/alternative, revise candidate not oracle; owner reviews threshold |
| G2 / PoC-02 | matched labelled speech + UI policy, calibration/holdout, delete/no-profile | other/unknown never rendered small by policy; measured false-shrink risk accepted; no biometric persistence without consent | default all large; direct ASR still testable; product acceptance of owner-size unmet until solved/approved |
| G4 / PoC-04 | accessible Compose fixture, physical font/contrast/navigation, real users | approved UI gates and measured usability; no misleading active state | redesign and retest |
| GA / Phase A review | direct full vertical session, privacy, reliable stop | in-scope accepted REQs and independent device + user evidence | no production release |
| G3 / Phase B PoC-03 | each app/device/version/route tested end-to-end; policy | supported tuples only, no degraded call | NOT_SUPPORTED/BLOCKED; native guide or alternative only with owner approval |

G0 precedes hardware spikes. G1, G2 and G4 can proceed independently with consent/appropriate questions resolved; S-06 requires acceptance of direct gates. No target app permission or cloud keys by default.

## 2. Reference device and design envelope
| Attribute | Official Y04 VN listing REF-12 | Actual test device |
|---|---|---|
| OS | ships Android14 / Funtouch OS 14 on official listing | owner reported Funtouch OS15; actual Android API/build pending (do NOT assume 35) |
| SoC | T7225, 8 cores, up to 1.8GHz, 12nm | verify available ABIs and native libraries (64-bit SoC does not prove 64-bit app ABI) |
| RAM | 4GB or 6GB LPDDR4X; virtual RAM separate | measure MemTotal and memory pressure; design lower 4GB variant |
| Storage | 64/128GB eMMC 5.1 | free private storage; test warm/cold model load |
| Display | 6.74 inch LCD, 720×1600, 60/90Hz | measure dp/density, font scale; 100/130/200% & custom large |
| Battery | 5500mAh typical | actual condition, battery saver/temperature/brightness; use observed delta not theoretical capacity |
| GPU/NPU | no validated inference acceleration | CPU-only baseline; optional acceleration only after evidence |

Proposed budgets on reference device: app+default assets ≤200MB installed model storage target, peak total app PSS ≤500MB target (monitor 4GB low-memory), sustained RTF p95 ≤0.7 as performance target, typical 120min continuous foreground, consumption ≤15 percentage points/hour net observed (proposed). Numbers not claims or official limits. Report exact installed/download/unpacked sizes separately; no assumption that model binary size equals RAM. Tune worker threads 1/2/4 with same fixtures; test throttling and warm-up; do not opt into RAM expansion to hide resource usage. Keep screen brightness fixed and power mode recorded.

## 3. PoC-00 — host and device discovery / launch fixture (S-00)
**Objective:** remove dependency ambiguity before ASR. On Windows PC install Android Studio and Platform Tools, SDK platform 35 + Build Tools 35.0.0, JDK17, Gradle 8.11.1 if wrapper absent; prototype AGP 8.9.2, Kotlin/Compose plugin 2.1.20, BOM 2025.03.01, Activity 1.10.1. Pins are conservative selection for API35 prototype, not current Play requirement; verify dependency resolution. Current execution workspace has Java21/Git/Python, but no Gradle/SDK/adb or connected phone. Android build cannot be claimed.
  
1. Back up user settings as appropriate; on personal Y04 with owner's permission enable Developer Options/USB debugging; connect trusted PC, manually accept RSA prompt; turn debugging off afterward. No root or bypass. 
2. Inspect with `python tools/device_probe.py --out evidence/private/device_profile.json` (optional --serial only to select user-approved device; script does not save serial). If no adb, no device, unauthorized or multiple without selection: exit blocked with clear message. No install, mic or app data read by probe. Captures selected system properties, actual SDK, ABI, MemTotal, display size/density, font scale, battery. Vendor OS label check Settings > About phone manually (system property might differ); do not capture IMEI, accounts, phone numbers.
3. Use Gradle installed in PATH to generate actual wrapper: `gradle wrapper --gradle-version 8.11.1 --distribution-type bin` (Linux/macOS) or same in PowerShell; validate generated wrapper checksum via official Gradle distribution SHA256, verify dependency downloads; no wrapper JAR bundled. Use `./gradlew :app:assembleDebug :app:testDebugUnitTest :app:lintDebug` or `.\gradlew.bat ...`. Install fixture only on consented device using Android Studio Run or `adb install -r app/build/outputs/apk/debug/app-debug.apk`; applicationId vn.alobanghe.poc provisional, separate from any future product. 
4. Open fixture; confirm “MẪU GIAO DIỆN — không thu âm”, adjust size, test back/navigation/rotation. No mic/network permission in seed manifest. No real transcript. Record screenshot with no identifiable content. 
5. After actual build, inspect `adb shell dumpsys meminfo vn.alobanghe.poc` baseline, manual screen capture, system accessibility and app battery settings. For follow-on engine spike, measure on-device speech recognizer available; API31+ createOnDeviceSpeechRecognizer only if isOnDeviceRecognitionAvailable; evaluate support vi-VN and downloaded pack via checkRecognitionSupport where API/engine supports, no cloud fallback. For SDK <31 skip A0. Record exact recognizer package/version when available without broad data.
   
**Test cases** P00-01 toolchain/version; P00-02 device probe real and blocked paths; P00-03 build/unit/lint; P00-04 fixture launch and no mic/network permission; P00-05 check actual OS/ABI/font.
**Evidence:** evidence/private/device_profile.json; sanitized tool versions, Gradle output, APK SHA256, screenshot, baseline PSS. Store private run files locally only; share redacted aggregate. Exit blocked if missing physical evidence; ADB command exit 0 is not device compatibility or full user acceptance.

## 4. PoC-01 — Vietnamese ASR (S-02; REQ-002/012/016)
### 4.1 Candidate list, license and selection
| ID | Engine/model | Execution | Purpose & gate |
|---|---|---|---|
| ASR-A0 | Android on-device SpeechRecognizer, vi-VN | native service; short utterance baseline, availability not assumed | API>=31/support check; default SpeechRecognizer may use network and not continuous (REF-13); no default cloud |
| ASR-A1 | Sherpa-ONNX `sherpa-onnx-zipformer-vi-int8-2025-04-20` | offline transducer + VAD; candidate INT8 | upstream marked Apache-2.0 REF-16; docs show ~74M files, not RAM; verify artifact provenance and license before use |
| ASR-A2 | PhoWhisper Tiny, then Base | Whisper.cpp or verified ONNX conversion | BSD-3-Clause model cards REF-17; conversion/runtime/tokenizer/license still review; base only if Tiny misses accuracy and resources allow |
| ASR-A3 | OpenAI multilingual Whisper tiny, quantized candidate | native whisper.cpp | Apache-2.0 model card; artifact/runtime/license check; comparison baseline, not .en |
| ASR-X1 | Sherpa Zipformer vi 30M INT8 2026-02-09 | offline transducer | upstream CC BY-NC-ND 4.0 (REF-15). EXCLUDED from default PoC implementation/distribution pending explicit rights review; runtime's permissive license not weights license. Do not convert/redistribute or use in commercial build merely because compiled ONNX is available. |
| ASR-X2 | Cloud recognizer | network | out of phase A prototype; no authorized upload; owner decision if needed later |

Run A1 and A2 Tiny first after license gate + A0 if available, A3 comparator and Base only if time/resources. No true streaming claim for offline transducers or Whisper; incremental window decode is experimental, measure duplicate/revision and compute load separately.

Model registry `benchmark/model_candidates.json` initial status not acquired; fill actual upstream revision, file list/checksum, artifact bytes, ABI, runtime version, provenance, license/NOTICE, model language, streaming class, sample rate input, token file/hash, preprocessing/thread config, approval basis. No network download script executing by default. Prefer safe ONNX/safetensors/ggml from verified source; do not load untrusted pickle or executable model code.

### 4.2 Harness experiment design
- Audio path candidate: mono PCM16 16kHz for models requiring it; use actual AudioRecord native rate or documented supported config, resample once outside UI. Buffer ~200–400ms pre-roll and bounded max segment length 4–8s as starting sweep; VAD sensitivity, endpoint 350/500/700ms hangover experiments; tune on calibration split only. No unbounded queue or audio in logs.
- For prerecorded fixtures, replay identical consented PCM to each local PCM-capable engine; start/end timestamps via monotonic device clock, label acoustic onset/end independently. ASR-A0 service may own mic; cannot force PCM. Test same scripts with acoustic replay via controlled speaker at fixed distance, label separate modality (not directly apples-to-apples with PCM).
- Cold vs warm: cold process start after force-stop test app only; load time; warm one pass after model ready. Run each test repeat three times on same configs; use median of repeated runs and report all variation. Fixed brightness, network airplane mode after model installed (verify Wi-Fi/mobile off), environmental background, speaker distance 0.5/1/2m; don't disable thermal safety.
- Thread sweep 1,2,4 (if runtime supports). Record p50/p95 as distinct for load, first meaningful partial and final, CPU wall / RTF, frame drop/gap counts, PSS at baseline/ready/p95 peak sampling every 5s (adb meminfo), 120min soak and thermal/battery. Measure control screen-only baseline and test app same brightness/refresh/environment; battery delta percentage points/h report raw+screen baseline, not fake energy estimate. Record OS battery saver, warnings, thermal status from app or approved local diagnostics.
- Separate **continuous conversation** trial: 5/15/120min mixed pauses and turns; VAD/noise/silence hallucination; stop then force idle; mic permission deny/revoke, route switch/other capture, storage/model corrupt, interruption, rotation; app no capture when background in phase A. No re-start without explicit user action.

### 4.3 Dataset design (no recorded audio in kit)
Repo provides scripted prompt catalog (synthetic text only, not corpus or results) covering short/long, family, commerce, dates/numbers/negation, dialect-friendly, rapid speech, overlap prompts and silence. Real data to collect only with explicit participant consent, pseudonymous IDs.
| Split | Proposed sample count | Purpose |
|---|---:|---|
| Discovery | 60–120 utterances (≥6 speakers incl 3 accents if feasible) | smoke, detect hardware limitations; not proof of KPI |
| Calibration | ≥120 utterances (speaker-disjoint from held-out) | VAD/threads/segment tuning and speaker threshold |
| Held-out comparison | ≥360 utterances, ≥12 independent speakers, balanced Bắc/Trung/Nam; quiet/household/noise | fixed protocol across engines; report imbalance, age variation and gender/voice only as needed |
| Release eval | ≥1,000 utterances, multiple speakers/devices; staged sample sizing | validate owner-approved targets and limits |
| Silence/no speech | ≥30 clips of varying length + soak segments | hallucination/text without speech; count per hour |
| Continuous | 5min/15min + 120min soak | interruptions, misses, thermal, battery, scheduler |

Collect natural reading/rephrasing with reference transcript manually labelled (two annotators on a subset), ground truth actual words, not blindly prompt text; self-correction, negation, digits spoken; timestamps labelled from waveform; privacy consent deletion timeline, not put voice recordings or transcripts in Git. Use fixed dataset manifest with speaker/split/condition/phrase IDs, hashes and counts; never place same speaker in calibration and test for ASR model choice. For speaker verification same owner's enrollment vs later held-out sessions **must** use same owner but distinct recordings; disjoint calibration and held-out owner groups. Folder `evidence/private/` ignored; only synthetic prompts or aggregate outward. No clinical claims.

### 4.4 Metric definitions / gate proposals
| Metric | Definition | Feasibility screen on Y04 (proposed) | Release target inherited/proposed (subject owner review) |
|---|---|---:|---:|
| WER-VI | micro Levenshtein on NFC + casefold + punctuation to separators; whitespace tokens (syllable-like Vietnamese) retain diacritics & negations; no digit-to-word rewriting | quiet ≤15%, household ≤22% | quiet ≤8%, household ≤15% |
| CER | micro edit on normalized non-space chars incl diacritics, code points | ≤12% quiet | ≤5% proposed |
| Critical exact match | human reference-critical entity spans (money/time/numbers/negative words) correctly transcribed, including absent/spurious; manually score independently | ≥90% discovery | ≥98% numbers/dates; ≥99% negations prior aspiration |
| First meaningful partial | speech onset -> first non-empty meaningful hypothesis (human/fixture check); p95, coverage | ≤1.2s if true streaming | ≤1s if true streaming |
| Final latency | speech offset -> final caption available, p95 | ≤2.5s direct, report endpoint length | ≤1.5s target |
| Coverage | non-missing successful utterance / all expected; failures counted as deletions (retain partial if recorded as hypothesis? evaluation contract fixed final only); missing/duplicate invalid input | ≥95% | 100% test cases or accepted exception |
| RTF | inference duration divided by audio duration; p95, measured same clock | ≤1.0 sustained | ≤0.7 target |
| Silence false text | clips with nonempty final text / silence hours (automated); actual individual utterance events/hour separately via soak logs | report both counts and hours | ≤1/hr target; require enough exposure |
| Peak app PSS | max sampled PSS observed (sampling interval stated, not instantaneous peak) | ≤600MB smoke | ≤500MB target |
| Model+app footprint | verified installed bytes including model | ≤250MB smoke | ≤200MB target |
| Soak | foreground continuous capture minutes, no crash/ANR, silence/recovery | 15min smoke | ≥120min |
| Battery | observed percentage point decrease / elapsed hour plus screen-only control, device condition | report on 15min then longer | ≤15pp/hour target |
| Offline | verified no egress, same fixtures in airplane mode (pack downloaded) | required for candidate local track | 100% approved local cases |

Feasibility thresholds distinguish early ranking from product thresholds; not permission to ship with weaker accuracy. Q-04 owner gate before release. For p95 nearest-rank ceiling; missing latency null and coverage reported (never silently omit failure). Benchmark CLI `tools/evaluate.py asr --manifest ... --observations ... --out ...` scores results offline; not inference. Validate strict complete one-result-per-expected-utterance, reject duplicates/extra, illegal enum/missing/negative timing; failure status must use empty hypothesis to score deletion. Distinguish legitimate no speech silence from blank failed recognition; p95 partial for streaming only, N/A endpointed; runtime evidence and manual review where metrics not automated. Include per condition/region aggregate and per-engine run external upload no.

### 4.5 ASR test catalog summary
| ID | Test | Pass or observation |
|---|---|---|
| P01-01 | verified artifact/ABI, cold and warm load | valid hash/license; actual load; record size/time |
| P01-02 | held-out quiet | WER/CER and coverage; unit or fixture match; errors reviewed |
| P01-03 | household/noisy + distance | metrics by subgroup, VAD/gap counts |
| P01-04 | negative words, numbers, names | manual critical token exact match; never LLM rewrite |
| P01-05 | latency partial/final + thread sweep | p95, N/A where nonstreaming, latency coverage; RTF |
| P01-06 | silence + noise-only | no fabrication assumption; report false-text rate |
| P01-07 | airplane mode | verified installed pack local; no hidden network fallback |
| P01-08 | 5/15/120min soak | no crash/ANR, memory, thermal, battery, no buffer overflow silent |
| P01-09 | permission/mic unavailable, background, stop | no fake listening, release, no unauthorized restart |
| P01-10 | invalid model/hash/native resource | rejection and clear fallback (no cloud), no crash |
Output: per-run metadata/version; manifest/observations CSV; JSON metrics, error samples privately, aggregation; ranked candidate/table and signed owner review. Do not persist personal content beyond consent. Primary decision: best candidate meeting license + local + fidelity + user-facing latency, then resource budget. If ranking required, use accuracy 35%, latency 30%, offline 20%, RAM/battery 10%, footprint 5%; non-negotiable gates first; no weighted average overriding a license/privacy/functional failure.

## 5. PoC-02 — owner speech verification (S-03, REQ-004/005/007/018)
**Purpose:** prioritize other speech, not authenticate identity or infer name. Enrollment opt-in; template encrypted only after owner approvals. Record 3–5 short phrases/30–60s candidate; evaluate enrolled owner in separate sessions (not enrollment samples); compare family similar voices, varied tone, cough/hoarseness, noise, other gender/age only if consent. Candidate Sherpa speaker recognition models (REF-06) choose license/ABI verified, CPU threads 1/2; no profile, overlap, short, low score, corrupt/deleted profile -> UNKNOWN. Diarization not proof of owner; no inference by loudness or proximity. Partial stays large; only final with high-quality classifier evidence may choose OWNER. Keep all-large safe mode but note it does not satisfy REQ-005 if owner smaller mandatory.

| Label | UI policy |
|---|---|
| confirmed OWNER, final & threshold & quality | smaller readable type (default 22sp; proposal), no hide in phase A |
| OTHER | large (default 32sp) |
| UNKNOWN, no profile, short/overlap, below threshold, partial | large; no hiding |

Calibration sample: ≥10 candidate owners + nonowners, separate from final group; choose threshold toward minimizing false shrink. Test ≥20 different enrolled owners, each 20 self and ≥20 other segments (≥400 labelled nonowner segments, report per owner and clustered dependence; repeated family voices not independent). True UNKNOWN/overlap distinct group, never silently exclude. Report matrix true OWNER/OTHER/UNKNOWN x predicted; false-shrink rate=all true OTHER rendered SMALL or HIDDEN / all true OTHER (including missing as separate missed-text indicator; not acceptable). Unknown shrink count target 0. Report owner recall, precision, UNKNOWN coverage, latency, missing segments, other shrink CI (Wilson descriptive; cluster limitations), audio+inference PSS cost. ≥95% classification and ≤1% false shrink prior targets. Feasibility: no unknown shrink, <2% true-other false shrink and ≥80% owner recall for exploration only, must not lower release criteria without approval. If 0/400 events, report denominator, not zero risk or population guarantee.
  
P02-01 enrollment opt-in/bypass; P02-02 clear owner/other; P02-03 similar voices; P02-04 noisy/weak/short/overlap; P02-05 profile absent/delete/engine mismatch; P02-06 partial and stale event; P02-07 concurrent ASR/SV sustained; P02-08 owner misclassifications and user review. No voice biometrics uploaded; don't put profile in benchmark CSV; consent & destruction policy confirmed before personal enrollment. Script `tools/evaluate.py speaker` scores paired labelled segment results, independently of classifier implementation. Report errors by participant privately.

## 6. PoC-04 — accessibility fixture and real user behavior (S-05)
Design tokens and SCR-02/03/06/07/09 in v1.0. Phase A no call CTA. Fixture is honest sample, non-recording; source uses system font scaling, role styles, no permission. Production requires start/stop mic not included today.
Test layout at physical Y04 (actual dp) and Android emulator 320/360/411/600dp, 100/130/200% system font and 24..64sp own size setting; portrait / landscape, RTL not required, Android Vietnamese glyph shape; TalkBack focus order/status announcement; high contrast/light/dark test. Validate real foreground, partial/final and scroll later when vertical slice implemented. Main button target ≥80dp adaptable, secondary ≥56dp, transcript contrast target ≥7:1, stable readable lines; owner always smaller yet readable, other unknown large, fit start/stop. TalkBack must not automatically speak every partial or create feedback.
  
| ID | Scenario | Oracle |
|---|---|---|
| P04-01 | Home/ready/stop one tap after setup | labels plain VN, action reachable; fixture only demonstrates preview button, not real mic |
| P04-02 | typography at min/extreme scaling | role order & no clipped transcript/action; adaptive scroll |
| P04-03 | tone/contrast/TalkBack | calculate real theme contrast; labels not color-only; manual TalkBack |
| P04-04 | partial, final, unknown, owner | no jitter/duplicate; unknown never shrink |
| P04-05 | scroll previous text/new content/rotation | no forced jump; resume latest |
| P04-06 | errors permission/model/audio | explicit next action; no misleading green/listening |
| P04-07 | user independently reads/carries conversation | measured completion and comprehension of held-out prompts |
| P04-08 | adverse settings | minimum tap area, text scaling, stop reachable; no hidden button |

Formative 5–8 willing target users (varied hearing, vision, digital familiarity); do not collect diagnosis/medical identifiers. Family helper initial setup only. Tasks: open, start 3min session, identify what other said (critical details), adjust text, read previous, stop, handle error. After first fixture user test, real audio app test. For release ≥20 participants proposed, report counts/confounds; ≥95% self-start/comprehension target; SUS ≥85 optional alongside qualitative feedback, not replace comprehension. No assertion of effectiveness from screenshot alone.

## 7. Phase B — PoC-03 call compatibility (S-04, S-08 deferred until A foundation)
REQ-006 retained. After direct gate, distinct hardware matrix for Zalo, Facebook Messenger, Viber, incoming/outgoing and voice/video, exact app/version/build, route speaker/earpiece/Bluetooth, user consent. Android playback capture constrained by usage and policy REF-01; mic sharing can silence REF-02; no AccessibilityService remote call capture REF-03, no root/hidden APIs. Direct capture evaluates legal permitted path only. Same-device acoustic optional if permitted, does not guarantee shared mic; two-device acoustic is face-to-face capture not integrated. Native Live Caption guide only if exact device/language/call supports it; no caption extraction. Separate own VoIP future. End-to-end evidence audio signal, real remote caption visible, no impact call, stop, permission revocation, policy pass, exact tuple. Default NOT_TESTED in `benchmark/templates/call_compatibility.csv`. G3 gate, no claim supported now.

## 8. Evidence schema, reproducibility, privacy
- Each run: run_id, UTC timestamp, device_profile hash (redacted), repo commit or source hash, Android/OS build, app build ID, modelId/rev/hashes, runtime/ABI, settings config, dataset manifest hash, test split, tester pseudonym, consent scope, temperature/power, method, output.
- ASR manifest: case_id, split, speaker_id, region, condition, kind (speech/silence), reference, duration_ms. Observations one row per case: case_id, status OK/FAIL, hypothesis, latency_mode STREAMING/ENDPOINTED, first_partial_ms, final_ms, infer_ms. All expected cases present, no dropped failures; evaluate by run/split (caller supplies one fixed manifest; no mixing calibration and heldout for final). For silence use no-speech duration; any text counts event. Critical entity annotation manual in template; score separately.
- Speaker manifest: segment_id, truth OWNER/OTHER/UNKNOWN. Observations: segment_id, predicted OWNER/OTHER/UNKNOWN, display LARGE/SMALL/HIDDEN/MISSING. Any hidden OTHER counts false shrink. Missing count separate and shows gap. No output raw audio. 
- Device probe is opt-in read-only ADB diagnostics; no secrets, serial, personal calls. Do not auto-click permissions. All private inputs/outputs in gitignored evidence/private; no model binaries in Git. Share aggregate no text by default, no voice data to coding-agent service. Use test corpus authorized for local use.
- All timers monotonic (milliseconds; speech start/end manually/fixture labelled). Record clock origin; don't mix host with device clocks. On-device UI rendered time from draw/semantics observation (record recognition callback separately). Pipeline test final_ms should mean final displayed, not just SDK callback; if measuring callback use distinct label and not UI KPI.
- Unknown / FAIL / BLOCKED / NOT_TESTED are different. No synthetic results counted toward real gates. Logs and metrics JSON are derived, not signed certification. Host tool validation cannot include capture accuracy.

## 9. Engineering execution, decision and handoff
S-01 decision scope accepted; remaining slices planned/blocked as applicable. PoC-00 first (S-00); owner confirm Q-03/04/05 for encoder+speaker/retention; Q-08 actual Y04 probe; resolve relevant P0s before software slice ready. Use fixture/host tests independent of pending hardware. Use startup-engineering readiness lint and one-shot verification; actual Android command only after wrapper/SDK available; record missing tools as BLOCKED, not fail product. Max 3 repair attempts by default; don't change acceptance oracle to pass. 
   
After Go decisions, implement S-06 direct vertical slice and S-07 hardening; S-09 Phase A release assessment excludes phase B call dependencies; S-04/S-08 then S-10 Phase B. Dependency graph in slices.json. Version/handoff docs/ in repository. Kickoff `CODEX_START.md`; work one slice at a time. No automatic background task or unattended agent orchestration, no live call capture, no device connected in current workspace.
