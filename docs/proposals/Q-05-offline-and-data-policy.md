# Q-05 proposal — offline requirement and data-retention policy

**Status:** proposed (`DEC-17`) · **Date:** 2026-12-20 · **Author:** Engineering under delegated
design authority · **Owner action:** one confirmation, or corrections

Q-05 asks whether offline is mandatory once the model is installed, and what the data policy
is: no history or audio persisted by default, model download only, no cloud. **The proposed
answer to all of it is yes**, specified below tightly enough to build and to test against.

## 1. Offline — mandatory

Once the model pack is installed, **core captioning must work fully with all radios off.**
Verified the only way that counts: the same fixtures re-run in airplane mode, not inferred from
reading the code (`REQ-012`, `AC-012`, `FT-07`, `P01-07`).

- **No hidden network fallback.** Model missing or unusable → an explicit user-visible setup
  state. The app **never** silently switches to a cloud recogniser (`ADR-03`, `UC-05`).
- `ASR-X2` (cloud recogniser) is **out of Phase A** entirely.
- `ASR-A0` (`Android SpeechRecognizer`) may use the network by default, so it is permitted
  **only** via `isOnDeviceRecognitionAvailable` + `createOnDeviceSpeechRecognizer` (API 31+),
  and is **skipped entirely below SDK 31**. The Y04 is API 35, so A0 is technically in range —
  but it owns its own microphone and cannot consume shared PCM, which constrains where it can
  sit in the pipeline.
- **No account, no backend, no telemetry** in direct mode.

## 2. Sanctioned network use — exhaustive

**Exactly one** outbound purpose is permitted in the product: **downloading the model/voice
pack**, over HTTPS from an approved origin, with checksum **and** licence manifest verified
before use, atomic move only after verification, and rollback to a known-good artefact on
failure. **Never during an active listening session.**

Everything else is prohibited, with no exceptions: no telemetry, no analytics, no remote
config, no crash reports containing content, no model auto-update mid-session.

**Never transmitted anywhere, under any circumstance:** audio, transcripts, voice embeddings,
device profiles, participant data — including to any coding-agent or developer service.

## 3. Retention defaults — Phase A is zero-persistence

| Data | Storage | **Retention** |
|---|---|---|
| Audio PCM | RAM only, bounded ring buffer | **none** — wiped at flush, at stop, and on process death. **Never written to disk.** |
| Transcript segments | RAM only, session lifetime | **none persisted** — cleared on stop and on backgrounding (Phase A is foreground-only, `ADR-08`) |
| Voice profile | App-private, Keystore-backed AEAD, excluded from backup | **until the user deletes it** — deletion purges derived caches synchronously and renders profile and cache immediately unusable (`AC-018`) |
| Diagnostic logs | Local only, non-content | **7-day rotation, ≤5 MB cap** — never audio, transcript text or embeddings |
| Research / benchmark data | `evidence/private/` only, consent-scoped, pseudonymous IDs | **destroyed within 90 days** of the gate decision it supports, or immediately on withdrawal of consent |

The 7-day/5 MB log window and the 90-day research window are the two genuinely new numbers
here; everything else restates `REQ-010`, `REQ-012` and `REQ-018`. Both are proposed as
defensible minima for diagnosis and for gate reproducibility respectively, and both are cheap
to shorten if the owner prefers.

`android:allowBackup="false"` is **already set** in the fixture manifest, so profile exclusion
from backup is structurally true today rather than aspirational.

## 4. User-initiated capture

`REQ-010` permits capture "theo ý người dùng" — by user intent. Proposed reading:

- **No save or export feature ships in Phase A at all.** Phase A therefore persists nothing,
  which is simply testable: a device search finds no audio or transcript artefact after a session.
- When such a feature is later designed, it must be an **explicit per-instance user action**,
  default off, with a visible indicator while active and a working stop — never automatic,
  never a background default, never retroactive over buffered audio.

## 5. What this does not do

This proposal does not license any model, does not authorise enrollment with a real voice (that
needs consent and `DEC-05`), and does not alter any `AC-xxx` oracle. `AC-010` and `AC-012`
already state the oracles; this supplies the policy they assume.

**Honesty obligation retained:** "offline" and "no egress" may be claimed only once verified in
airplane mode with the pack installed — never inferred from source review.
