# ADR-001 — Retire the Gradle 8.11.1 build baseline

**Status:** **accepted** — `DEC-12` confirmed by the owner 2026-12-20, after the baseline was verified by a real build on the physical Y04 · **Decision of record:** `DEC-12` in `docs/decisions.json` · **Date:** 2026-12-20
**Supersedes:** `DEC-11` (provisional pinned fixture toolchain) · **Change:** `CHG-05` · **Evidence:** `EV-15` · **References:** `REF-22`, `REF-23`, `REF-24`

`DEC-12` is the canonical decision. This document is the narrative behind it. `ADR-01..10` in
`docs/AloBaNghe_04_Technical_Architecture_and_Technology_PoC_Specification_v1.0.md` are prose
engineering proposals in that specification and are unrelated to this numbering.

## Context

`docs/AloBaNghe_05_Technology_PoC_Specification_v1.1.md` §3 pins **Gradle 8.11.1** for PoC-00, with
AGP 8.9.2, Kotlin and Compose compiler plugin 2.1.20, JDK 17, SDK platform 35 and Build-Tools 35.0.0.
Those pins were a deliberately conservative selection made in a preparation workspace that had no
Gradle, no SDK and no device, so **the wrapper was never generated and nothing has ever been built**.
Slice `S-00` remains `blocked` on the `android_build` check.

Two facts changed the picture:

1. **Gradle 8.11.1 is End of life.** `gradle.org/releases` classifies it as "Everything else. No new
   fixes. Security fixes available by subscription", and the subscription lines are `9.3.x–9.8.x` and
   `7.6.6` — 8.11.x is not among them. The only Gradle 8 line still receiving security fixes is
   8.14.x, which ends at **8.14.9**, described as "Last minor of Gradle 8. Receives critical bug
   fixes and security fixes only, until Gradle 10 ships."
2. **Gradle 8.11.1 is affected by two unpatched advisories.**

   | Advisory | Severity | Affected | Patched | 8.11.1 |
   |---|---|---|---|---|
   | GHSA-586q-8676-p43g — code injection in Kotlin DSL **plugin accessors** | Critical, CVSS v4 **9.3** | `>= 5.3, <= 8.14.8` | 8.14.9 / 9.9.4 | **affected** |
   | GHSA-882j-w269-vr32 — `includeModule` content filter matches by regex | High, 8.9 | `>= 8.1, <= 8.14.8` | 8.14.9 / 9.9.4 | **affected** |

   Neither carries a CVE ("No known CVE"). The advisory's own remedy is "Upgrading Gradle is our
   recommended fix"; no 8.11.x patch is offered.

The Critical advisory is not abstract for this repository: the build uses the Kotlin DSL (`.kts`)
**and** version-catalog plugin accessors (`alias(libs.plugins.android.application)` and siblings),
which is precisely the mechanism named in the advisory.

Correcting the baseline now — before a wrapper exists and before any build output depends on it —
costs almost nothing. Correcting it after PoC-00 evidence is collected would invalidate that
evidence.

## Decision

Adopt **Technology Baseline v1.2** (`docs/technology-baseline-v1.2.md`):

| Component | From (v1.1) | To (v1.2) |
|---|---|---|
| Gradle | 8.11.1 | **8.14.9** |
| Android Gradle Plugin | 8.9.2 | **8.13.2** |
| Kotlin / Compose compiler plugin | 2.1.20 | **2.3.21** |
| JDK | 17 | **17** (unchanged) |
| compileSdk / targetSdk | 35 / 35 | **35 / 35** (unchanged) |
| minSdk | 29 | **29** (unchanged) |
| SDK Build-Tools | 35.0.0 | **35.0.0** (unchanged) |
| Compose BOM | 2025.03.01 | **2025.03.01** (retained) |
| Activity Compose | 1.10.1 | **1.10.1** (unchanged) |

The wrapper is generated from the official distribution with `distributionSha256Sum` set, and the
generated `gradle-wrapper.jar` is validated against Gradle's published wrapper-JAR checksum.

**AGP 8.13.2 is not interchangeable with 8.13.0.** The AGP 8.13 release notes state "Android Gradle
plugin 8.13.2 uses R8 8.13.19 which supports Kotlin 2.3", and `developer.android.com/build/kotlin-support`
gives Kotlin 2.3's required R8 as exactly 8.13.19. 8.13.2 is therefore the minimum AGP patch that
supports Kotlin 2.3, not an arbitrary choice.

## Alternatives considered

**Stay on Gradle 8.11.1.** Rejected. It leaves an End-of-life build tool with an unpatched Critical
advisory directly on the build path, and no upstream fix will ever arrive.

**Patch within the 8.11.x line.** Not possible. No 8.11.x patch exists and none is planned.

**Jump to Gradle 9.x + AGP 9.x.** Rejected for this task and explicitly excluded by the owner.
AGP 9.0.1 requires Gradle 9.1.0 and brings behaviour changes (including Kotlin's `kotlin-android`
plugin becoming unnecessary and erroring) that need their own compatibility assessment. Gradle 9.9.4
is current, so this remains a reasonable future direction — as a separate, approved decision.

**Upgrade Kotlin beyond 2.3.** Rejected. AGP 8.13 accepts Kotlin only up to 2.3; Kotlin 2.4/2.5 would
force AGP 9.x and therefore Gradle 9.x.

**Bump the Compose BOM at the same time.** Deferred. The owner's instruction is to retain the BOM
unless a *verified* compatibility issue requires otherwise, so it is retained and tested.

## Consequences

- The only build-script change is two version numbers in `gradle/libs.versions.toml`. A scan for
  everything Kotlin 2.3 breaks — a `kotlinOptions` block, `kotlin.compiler.preciseCompilationResultsBackup`,
  `kotlin.compiler.keepIncrementalCompilationCachesInMemory`, `-language-version=1.8` — found **none
  of them present**. `app/build.gradle.kts` is expected to need no edit.
- `tools/android_check.py` previously gated on the literal string `Gradle 8.11.1`. It becomes a
  minimum-floor check accepting `>= 8.14.9` and `< 9.0.0`, which keeps Gradle 9 out of scope by
  construction while surviving future 8.14.x patches.
- `docs/AloBaNghe_05_Technology_PoC_Specification_v1.1.md` is **not modified**. Its §3 toolchain pins
  are superseded by v1.2; every other part of its PoC-00 design still governs. `VALIDATION_REPORT.txt`
  is also left intact as a dated record of a past run.
- `gradle/wrapper/gradle-wrapper.jar` becomes a committed binary, as is standard — checksum-verified
  before staging.
- Two things remain **unverified by documentation** and are settled only by an actual build:
  Compose BOM 2025.03.01 against the Kotlin 2.3.21 Compose compiler (Google publishes no
  compiler-to-runtime minimum), and AGP 8.13 against Gradle 8.14.x (Google publishes a minimum Gradle
  version but no maximum).

## Verification obligation

This decision is **not** verified by documentation review. It is verified only when
`./gradlew :app:assembleDebug :app:testDebugUnitTest :app:lintDebug` completes against the real SDK,
and the wrapper distribution and JAR checksums both match the published values. Until then the
baseline is `proposed`, not confirmed. If the Compose compiler rejects BOM 2025.03.01, that is a
verified compatibility issue to be raised as a separate decision — the BOM is not to be bumped
silently.
