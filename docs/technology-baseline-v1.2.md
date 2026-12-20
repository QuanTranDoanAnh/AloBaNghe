# AloBaNghe — Technology Baseline v1.2

**Date:** 2026-12-20 · **Status:** proposed — pins declared, build verification pending
**Status:** **confirmed by the owner 2026-12-20** · **Decision:** `DEC-12` (supersedes `DEC-11`, now superseded) · **Change:** `CHG-05` · **Evidence:** `EV-15` · **References:** `REF-22`, `REF-23`, `REF-24`
**Rationale:** `docs/adr/ADR-001-retire-gradle-8.11.1.md`

This is a **toolchain addendum**. It supersedes the build-tool pins in
`docs/AloBaNghe_05_Technology_PoC_Specification_v1.1.md` §3 and nothing else. That specification is
retained unmodified and the remainder of its PoC-00 design — device probe, fixture launch, evidence
requirements, test cases `P00-01..05` — still governs. No requirement, acceptance criterion
(`AC-001..020`), architecture decision or product scope changes. `REQ`/`AC` IDs are untouched.

This file is deliberately **not** named `AloBaNghe_06_*.md`: `tools/validate_repo.py` asserts that
exactly five `docs/AloBaNghe_*.md` specifications exist, and that guard is left intact.

## 1. Pin set

| Component | v1.2 pin | Declared in |
|---|---|---|
| JDK / Java toolchain | **17** | `app/build.gradle.kts` (`jvmToolchain(17)`, source/target 17) |
| Gradle wrapper | **8.14.9** | `gradle/wrapper/gradle-wrapper.properties` |
| Android Gradle Plugin | **8.13.2** | `gradle/libs.versions.toml` (`agp`) |
| Kotlin Gradle Plugin | **2.3.21** | `gradle/libs.versions.toml` (`kotlin`) |
| Kotlin Compose Compiler Plugin | **2.3.21** | same `kotlin` ref — the plugin tracks the Kotlin version |
| compileSdk | **35** | `app/build.gradle.kts` |
| targetSdk | **35** (PoC only) | `app/build.gradle.kts` |
| minSdk | **29** | `app/build.gradle.kts` |
| SDK Build-Tools | **35.0.0** | SDK installation |
| Compose BOM | **2025.03.01** (retained) | `gradle/libs.versions.toml` (`composeBom`) |
| Activity Compose | **1.10.1** (retained) | `gradle/libs.versions.toml` |
| JUnit | **4.13.2** (retained) | `gradle/libs.versions.toml` |

targetSdk 35 is a **PoC pin, not a Play Store release target**. Android's published target-API
requirements for distribution are a separate matter and are not addressed here.

## 2. Why 8.11.1 was retired

Gradle 8.11.1 is classified **End of life** by Gradle and is inside the affected range of two
advisories patched only in 8.14.9: **GHSA-586q-8676-p43g** (Critical, CVSS v4 9.3 — code injection in
Kotlin DSL *plugin accessors*, affected `>= 5.3, <= 8.14.8`) and **GHSA-882j-w269-vr32** (High, 8.9 —
`includeModule` content filter matched by regular expression, affected `>= 8.1, <= 8.14.8`). Neither
has a CVE. No 8.11.x patch exists. This build uses the Kotlin DSL and version-catalog plugin
accessors, so the Critical advisory is on this repository's build path. Full reasoning and the
alternatives considered are in `docs/adr/ADR-001-retire-gradle-8.11.1.md`.

## 3. Compatibility basis

| Claim | Requirement | Source |
|---|---|---|
| Gradle 8.14.9 ≥ AGP 8.13's minimum | AGP 8.13 minimum **and** default Gradle is 8.13 | `REF-23` |
| Gradle 8.14.9 within KGP range | KGP 2.3.20–2.3.21 supports Gradle **7.6.3–9.3.0** | `REF-24` |
| AGP 8.13.2 within KGP range | KGP 2.3.20–2.3.21 supports AGP **8.2.2–9.0.0** | `REF-24` |
| AGP 8.13.2 supports Kotlin 2.3 | Kotlin 2.3 requires AGP 8.2.2–8.13 and **R8 8.13.19**; "AGP 8.13.2 uses R8 8.13.19 which supports Kotlin 2.3" | `REF-23`, `REF-24` |
| JDK 17 sufficient | AGP 8.13 minimum **and** default JDK is 17 | `REF-23` |
| compileSdk 35 supported | AGP 8.13 maximum is API **36.1**; API 35 requires AGP ≥ 8.6.0 | `REF-23` |
| Build-Tools 35.0.0 sufficient | AGP 8.13 minimum Build-Tools is **35.0.0** | `REF-23` |
| Kotlin 2.3 migration safe here | `kotlinOptions`, the two removed `kotlin.compiler.*` properties and `-language-version=1.8` are **all absent** from this repository | `REF-24` + repository scan |

**AGP 8.13.2 is the minimum AGP patch that supports Kotlin 2.3.** AGP 8.13.0 bundles an older R8.

## 4. Explicitly unverified — must not be claimed

| Item | Status | How it gets settled |
|---|---|---|
| Compose BOM 2025.03.01 with the Kotlin 2.3.21 Compose compiler | **UNVERIFIED** — Google publishes no compiler-to-runtime minimum, and the BOM-to-library mapping is behind an interactive selector | Actual `:app:assembleDebug`. `IncompatibleComposeRuntimeVersionException` is a real failure mode. On failure: stop and raise a separate decision; **do not bump the BOM silently** |
| AGP 8.13 against Gradle 8.14.x | **UNVERIFIED** — minimum Gradle is published, no maximum is | Actual build and lint |
| AGP 8.13.2 artifact resolvable on Google Maven | **UNVERIFIED** — confirmed only via a mention in the 8.13.0 release notes | Dependency resolution during the build |

Documentation review is **not** compatibility evidence. Until the build runs, this baseline is
`proposed`.

## 5. Artefact integrity

| Artefact | SHA-256 |
|---|---|
| `gradle-8.14.9-bin.zip` | `a74b0d619ee5e00f660528209c00d653b176ff2bdd98f449573c5817c74cb8ff` |
| `gradle-8.14.9-wrapper.jar` | `ad16bca46cb71bb5887c546860d93992aeee35c1fdaf4a242b0a612375d937e0` |

Published at `https://services.gradle.org/versions/all` and `https://gradle.org/release-checksums/`.
These verify **different artefacts**: the first is written to `distributionSha256Sum` in
`gradle/wrapper/gradle-wrapper.properties`; the second validates the generated
`gradle/wrapper/gradle-wrapper.jar`. Both are re-fetched and compared against a locally computed
`shasum -a 256` at migration time rather than trusted from transcription.

## 6. Verification commands

```
python3 tools/validate_repo.py
python3 -m unittest discover -s tests -v
./gradlew --version
shasum -a 256 gradle/wrapper/gradle-wrapper.jar
./gradlew :app:assembleDebug :app:testDebugUnitTest :app:lintDebug --console=plain
python3 tools/android_check.py
```

`tools/android_check.py` enforces Gradle `>= 8.14.9, < 9.0.0`. A missing tool or unresolvable
artefact is **BLOCKED**, not FAIL.

## 7. Out of scope

Gradle 9 and AGP 9 (separate compatibility assessment and approval required — `REF-22` notes Gradle
9.9.4 and AGP 9.0.1 are current) · Kotlin 2.4/2.5, which would force AGP 9.x · compileSdk or
targetSdk 36 · Build-Tools 36.0.0 and the locally installed `android-37.0` platform · Play Store
target-API policy · any ASR, speaker-verification, audio-capture or permission work.
