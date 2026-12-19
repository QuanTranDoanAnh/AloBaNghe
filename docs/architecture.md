# Current architecture baseline (v1.1)
Narrative and contracts in `AloBaNghe_04_Technical_Architecture_and_Technology_PoC_Specification_v1.0.md`; device-specific refinements in `AloBaNghe_05_Technology_PoC_Specification_v1.1.md`.
  
## Decisions
DEC-08 direct first; DEC-09 Vivo Y04 Funtouch OS15 reported. ADRs in v1.0 remain engineering proposals, candidate toolchain pinned for local fixture only. No backend or account in proposed direct mode; no automatic cloud. App-local metadata and profile if approved; volatile transcript, no audio storage by default.

## Runtime boundary and evolution
Start as one Gradle app module with package seams: feature/conversation (display), core/conversation (speaker presentation policy), future core/audio, engine/asr, engine/speaker, core/session, feature/setup. Implement audio first in a debug research harness only after readiness decision. AudioRecord owned by source adapter; VAD, bounded PCM, ASR and classifier worker, assembler keyed by session/segment/revision, Compose view state; cancellation propagates and native resources release. AndroidSpeechRecognizer baseline owns its own audio and cannot pretend to consume common PCM. Avoid multi-module overhead until measured.

## Phase A candidate order
A1 offline Sherpa Zipformer 2025 INT8 (REF-16 conditional provenance); A2 PhoWhisper Tiny/Base through compatible native runtime, A3 multilingual Whisper Tiny, A0 on-device Android baseline only. Zipformer 30M excluded from default pending rights (REF-15). All variants await real device results; no winner claimed. Models are not included. CPU-only first, actual ABI/driver/RAM discovery. Separate evaluation of first partial vs endpointed final.

## Failure semantics
Permission denied/revoked, silent source or gap, engine model missing, overload, profile invalid -> explicit user state; unknown speaker large, no hiding under uncertainty, no unknown or cloud auto-substitution. Versioned artifact/hash manifest and no raw data in log. 
