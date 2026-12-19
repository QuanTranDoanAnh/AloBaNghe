# AloBaNghe — current product intent (v1.1 addendum)
**18/12/2026 · Confirmed scope decision + engineering proposals**
Canonical behavior: requirements.json; original four v1.0 MD specs retained as historical baseline; this addendum plus current ledgers and decision log control phase sequencing.

## Confirmed
- DEC-01..03: AloBaNghe, Vietnamese Android accessibility for older adults and users with hearing/vision limitations; other speaker large, owner smaller, direct + eventual third-party calls.
- DEC-08: phased development with direct first; no gate of external call capture blocking direct PoC/phase A.
- DEC-09: reference device Vivo Y04, user reports Funtouch OS 15. Device facts not measured.

## Phase A — direct conversation only
Goal: open -> one tap listen -> Vietnamese caption -> large other/unknown / smaller confirmed owner -> stop; readable/simple. Candidate offline-first, no account, no persistent content, opt-in voice enrollment, no LLM rewrite, foreground session. Proposed requirements REQ-007..012, 015..018 remain proposed; Q-03/04/05 unresolved. Only non-personal fixture and non-capture setup now; no enrollment/testing personal voice until consent and decisions.

## Phase B — calls
REQ-006 persists as confirmed intent. REQ-013/014 and PoC-03 now scheduled after direct foundations. Third-party call features not included in Phase A release checklist or home fixture CTA. Compatibility status never inferred; no Accessibility API or privileged capture workarounds; user decides fallback after evidence. Own VoIP is separate deferred feature.

## Target device caveat
Official Y04 VN page lists factory Android14/Funtouch14 and 4/6GB physical RAM variants. Actual reported Funtouch15 is authoritative as user report, not proof API level or build. First device discovery records OS/API, RAM, ABI, display density, free space and audio service support.

## Next
Use docs/AloBaNghe_05_Technology_PoC_Specification_v1.1.md; Q-08 actual device evidence, Q-03/04/05 owner review. No released APK yet.
