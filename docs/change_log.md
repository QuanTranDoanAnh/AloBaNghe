# Change baseline
| Change | Owner/source | Decision | Affected |
|---|---|---|---|
| CHG-01 | Product owner, SRC-01 S04 | Direct-first phased approach; REQ-006 product goal retained, no Phase A call-release gate | DEC-08; Q-01 resolved; S-04/S-08 external phase; S-09 A-only; new S-10 B release |
| CHG-02 | Product owner, SRC-01 S04 | Vivo Y04 Funtouch OS15 reported reference | DEC-09; Q-02 resolved device choice, Q-08 actual device evidence open; all PoCs |
| CHG-03 | Engineering proposal, REF-15..17 | Candidate license review before use; Zipformer 30M excluded pending rights; alternatives not yet cleared | DEC-10 proposed; model manifest and PoC-01 |
| CHG-04 | Engineering proposal, REF-18..20 | Minimal native Android/Kotlin Compose fixture + host metric tools | DEC-11 proposed; no SDK build verified |
| CHG-05 | Engineering proposal, REF-22..24 | Technology Baseline v1.2: retire End-of-life Gradle 8.11.1 (Critical GHSA-586q-8676-p43g, High GHSA-882j-w269-vr32); adopt Gradle 8.14.9 / AGP 8.13.2 / Kotlin 2.3.21, JDK17 and SDK35 unchanged | DEC-12 proposed, supersedes DEC-11; v1.1 retained unmodified; Compose BOM compatibility pending actual build |
| CHG-06 | Owner-authorized device probe 2026-12-20, SRC-03/EV-16 | S-00 device probe executed on the authorized physical Vivo Y04: Android 15 / API 35 / arm64-v8a / 4 GB variant / 320 dp effective / font scale 1.3 verified by read-only ADB; BLK-02 cleared | EV-16 and SRC-03 added; DEC-09 unchanged (still confirmed) but its 'not yet verified' clause is now superseded in fact by EV-16; vendor OS label resolved by owner Settings read ('Funtouch OS 15', corroborating DEC-09) against property vos 6.0 - EV-16 statement amended pre-commit to record this, no silent change; Q-08 REMAINS OPEN - ASR-A0 service capability still unqueried (PoC-01 scope) and owner resolution outstanding |

Prior four specs retained unmodified, with original JSON ledger snapshots in archive/v1.0. Canonical current ledgers in docs/ (same IDs, no silent requirement removal). No owner approvals inferred for Q-03..05/06/07.
