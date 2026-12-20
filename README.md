# AloBaNghe — Phase A / Technology PoC repository starter v1.1

**Không nghe rõ, vẫn hiểu nhau.** Vietnamese accessibility application — direct listening first; reference Vivo Y04 reported Funtouch OS15.
This is a development repository seed with **non-recording** Jetpack Compose sample UI, independent host metric tools, original specs, detailed PoC design, and project ledgers. No actual ASR, speaker enrollment, captured audio, model binaries, APK or tested call integration. No remote Git repository created.

## Start here
1. Read `CODEX_START.md`, `AGENTS.md`, `docs/intent.md`, `docs/spec.md`, `docs/architecture.md`, `docs/AloBaNghe_05_Technology_PoC_Specification_v1.1.md`. Original specs v1.0 preserved. Current decisions DEC-08/09 supersede phase sequencing; Q-03/04/05/08 remain open. 
2. Run host checks (Python 3.10+ standard library, no pip or network):
   ```powershell
   python -m unittest discover -s tests -v
   python tools/validate_repo.py
   ```
3. Git: extracted source is Git-ready (no .git history/remote exported). In this directory run `git init -b main`, review files, `git add .` and commit only after checking ignored/private files. No push without owner choice.
4. Device & Android toolchain (S-00, owner PC): use Android Studio/JDK17, Platform Tools, SDK platform35, Build Tools35.0.0, trusted Gradle 8.14.9 (Baseline v1.2; 8.11.1 is end-of-life). Configure project SDK via Android Studio (local.properties, ignored) or ANDROID_HOME. Gradle version pins in gradle/libs.versions.toml. Wrapper IS now bundled and checksum-verified (Baseline v1.2): `gradlew`, `gradlew.bat`, `gradle/wrapper/gradle-wrapper.jar` (SHA-256 `ad16bca4…937e0`) and `gradle-wrapper.properties` with `distributionSha256Sum` pinned — just run `./gradlew`. To regenerate from scratch:
   ```powershell
   gradle --version
   gradle wrapper --gradle-version 8.14.9 --distribution-type bin --gradle-distribution-sha256-sum a74b0d619ee5e00f660528209c00d653b176ff2bdd98f449573c5817c74cb8ff
   .\gradlew.bat --version
   .\gradlew.bat :app:assembleDebug :app:testDebugUnitTest :app:lintDebug
   ```
   Verify official Gradle distribution checksum (https://gradle.org/release-checksums/) in wrapper `distributionSha256Sum`, and review dependencies before sharing. On macOS/Linux use ./gradlew. `python tools/android_check.py` runs actual three checks or returns blocked if tools absent. Toolchain pins proposed, no guaranteed build until Gradle executed; target35 for local PoC NOT future Play release.
5. With consenting device owner, enable developer options + USB debugging, plug Vivo Y04, manually approve RSA. Run:
   ```powershell
   adb devices
   python tools/device_probe.py --out evidence/private/device_profile.json
   ```
   If multiple devices, select --serial; profile excludes serial. Manually confirm Funtouch label and exact Android version via Settings. No raw device profile in Git. When ready, Android Studio Run or `adb install -r app/build/outputs/apk/debug/app-debug.apk` (only owner-authorized test phone, debug applicationId `vn.alobanghe.poc`). Open sample, enlarge/shrink, rotate, screenshot using synthetic text. Disable USB debugging afterward.
6. Resolve Q-03/04/05 (fallback, acceptance thresholds, offline/privacy/enrollment), then execute PoC per one slice, validate physical evidence before implementation. Call PoC-03 Phase B.

## Repository map
```
AloBaNghe/
  app/                         # Kotlin/Compose sample app; no permissions or inference
  gradle/libs.versions.toml    # prototype dependency pins; wrapper generated locally
  docs/                        # v1.0 specs + current addenda, PoC v1.1, slices, ledgers
  .startup/                    # toolkit config/state (actual checks)
  AGENTS.md, CODEX_START.md    # repo-specific rules & exact kickoff
  tools/                       # read-only device probe, evaluation, Android check, spec validation
  tests/                       # executable Python tests (plus unbuilt Kotlin tests in app)
  benchmark/                   # synthetic prompt/observation templates, candidate registry
  evidence/                    # private outputs gitignored
```

## Verification
- Host unit tests validate metrics (WER/CER, failure, missing result, latency coverage, classifier shrink) and mocked ADB selection/extraction. Synthetic benchmark input is not phone/model data.
- Kotlin unit tests for fail-safe presentation policy included, **not executed** pending Gradle/JDK17/SDK.
- No Gradle wrapper bundled, native build/install not verified. Actual mic permission not present in fixture and no audio/network calls.
- Real phone measurements, license clearance, owner-approved thresholds and user validation required. See VALIDATION_REPORT.txt.
