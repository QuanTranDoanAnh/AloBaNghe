# AloBaNghe — current product intent (v1.1 addendum)
**18/12/2026 · Confirmed scope decision + engineering proposals**
Canonical behavior: requirements.json; original four v1.0 MD specs retained as historical baseline; this addendum plus current ledgers and decision log control phase sequencing.

## Confirmed
- DEC-01..03: AloBaNghe, Vietnamese Android accessibility for older adults and users with hearing/vision limitations; other speaker large, owner smaller, direct + eventual third-party calls.
- DEC-08: phased development with direct first; no gate of external call capture blocking direct PoC/phase A.
- DEC-13 (supersedes DEC-09): reference device Vivo Y04, device facts MEASURED by authorized read-only probe 2026-12-20 (EV-16): Android 15 / API 35, arm64-v8a, UNISOC UMS9230H, 4 GB variant with ~1.1 GiB free, 320 dp effective width, font scale 1.3, locale vi-VN. Settings reads 'Funtouch OS 15', corroborating the original owner report.

## Phase A — direct conversation only
Goal: open -> one tap listen -> Vietnamese caption -> large other/unknown / smaller confirmed owner -> stop; readable/simple. Candidate offline-first, no account, no persistent content, opt-in voice enrollment, no LLM rewrite, foreground session. Proposed requirements REQ-007..012, 015..018 remain proposed - note REQ-004/005/007/009/018 now have owner-confirmed POLICY via DEC-14, but their ledger status is unchanged and archive-pinned; Q-04/05 unresolved. Only non-personal fixture and non-capture setup now; no enrollment/testing personal voice until consent and decisions.

## Phase B — calls
REQ-006 persists as confirmed intent. REQ-013/014 and PoC-03 now scheduled after direct foundations. Third-party call features not included in Phase A release checklist or home fixture CTA. Compatibility status never inferred; no Accessibility API or privileged capture workarounds; user decides fallback after evidence. Own VoIP is separate deferred feature.

## Target device caveat
Official Y04 VN page lists factory Android14/Funtouch14 and 4/6GB physical RAM variants. Actual reported Funtouch15 is authoritative as user report, not proof API level or build. First device discovery records OS/API, RAM, ABI, display density, free space and audio service support.

## Next
Use docs/AloBaNghe_05_Technology_PoC_Specification_v1.1.md; Q-08 actual device evidence, Q-03/04/05 owner review. No released APK yet.
