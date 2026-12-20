# Device probe — S-00 / Technology PoC-00 (Vivo Y04)

**Run date:** 2026-12-20 · **Evidence class:** `ADB_DEVICE_PROBE_ONLY` ·
**Decision of record:** `DEC-09` (reference device) · **Gate:** `G0` · **Question:** `Q-08`

Raw profile: `evidence/private/device_profile.json`
(format `alobanghe.device_profile.v1`, gitignored and `Read`-denied). This document is the
**sanitized, shareable** summary. No serial, IMEI, account, contact, message or app data was
captured. The build fingerprint was deliberately **not** read into the report context.

## Authorization

The owner connected the physical device over USB, enabled USB debugging, manually accepted
the RSA prompt, and authorized read-only ADB diagnostics for PoC-00 in session on
2026-12-20. No root, no `remount`, no `pm grant`, no `appops`, no `settings put`, no
`screenrecord`, no `input`. Nothing was installed or modified on the device.

## Method

`adb devices -l` (exactly one authorized device), then `tools/device_probe.py`, plus
read-only `getprop`, `cat /proc/meminfo`, `df -h /data`, `wm size`, `wm density`,
`settings get system font_scale`, `dumpsys battery`.

## Observed facts

| Fact | Value | Source |
|---|---|---|
| Manufacturer / brand | `vivo` | from property |
| Model | **`V2430`** (`ro.product.name` `V2430T`, vendor `PD2442F_EX`) | from property |
| Release name | **`Y04`** (`ro.vivo.product.release.name`; camera watermark `vivo Y04`) | from property |
| **Android release** | **15** | from property |
| **API level** | **35** | from property |
| Build number | `PD2442DF_EX_A_15.1.26.0.W20` | from property |
| Security patch | 2026-07-01 | from property |
| Vendor OS label | `ro.vivo.os.name` = `vos`, `ro.vivo.os.version` = **`6.0`** | from property |
| Vendor OS label (marketing) | **Funtouch OS 15** | **from Settings → About phone (owner-read, 2026-12-20)** |
| **ABI list** | `arm64-v8a, armeabi-v7a, armeabi` (64-bit primary `arm64-v8a`) | from property |
| SoC | Spreadtrum/UNISOC **UMS9230H**, platform `ums9230` | from property |
| **Physical RAM** | `MemTotal` 3 841 612 kB = **3.66 GiB → 4 GB variant** | from property |
| RAM available at probe | 1 161 520 kB = 1.11 GiB | from property |
| `/data` capacity / free | 103 GB total, **68 GB available** (34% used) | from property |
| Display | **720 × 1600 px**, physical density **300 dpi** | from property |
| Display density override | **360 dpi active** (owner display-zoom setting) | from property |
| Effective width | **320 dp** at the active 360 dpi (384 dp at physical 300 dpi) | derived |
| **System font scale** | **1.3 (130%)** — already raised by the owner | from property |
| Device locale | `persist.sys.locale` = **`vi-VN`** | from property |
| Battery | 100%, 34.4 °C, status 5 (full) | from property |

## Comparison against Technology Baseline v1.2

| Baseline pin | Device | Verdict |
|---|---|---|
| `minSdk` 29 | API 35 | **satisfied** — device is 6 levels above the floor |
| `targetSdk` 35 | API 35 | **exact match** — no platform compatibility mode applies |
| `compileSdk` 35 | API 35 | **satisfied** |
| ABI `arm64-v8a` | `arm64-v8a` primary | **satisfied** — 64-bit app ABI available |
| JDK 17 / Gradle 8.14.9 / AGP 8.13.2 / Kotlin 2.3.21 | host-side only | no device constraint |

**The baseline requires no change as a result of this probe.**

## Findings

1. **`do NOT assume 35` resolved — favourably, and by measurement.** PoC v1.1 warned against
   assuming API 35, and the official Y04 VN listing advertises Android 14. The actual unit
   runs **Android 15 / API 35**, exactly matching `compileSdk`/`targetSdk`. This was
   *verified*, not assumed.
2. **The device is the 4 GB variant** — the lower of the two Y04 configurations, and
   therefore the intended design target. Only **1.11 GiB was free** at probe time, which is
   a genuine constraint on any future on-device ASR model and must be treated as the
   memory envelope for PoC-01/02.
3. **The SoC is a UNISOC UMS9230H**, not Qualcomm or MediaTek. There is no Hexagon DSP and
   no documented NPU; NNAPI coverage on this family is typically absent or minimal. Plan on
   **CPU-only inference** on `arm64-v8a` for engine selection. This is a PoC-01/02 input,
   not a PoC-00 blocker.
4. **The device already sits at the hardest corner of the accessibility matrix.** With the
   owner's 360 dpi display zoom the usable width is **320 dp — the narrowest matrix width**
   — *and* the system font scale is already **130%**. Layout work therefore has to hold at
   320 dp × 130% as the owner's real baseline, not as an extreme.
5. **Device locale is `vi-VN`**, consistent with the product's target.
6. **Vendor OS label resolved — `DEC-09` is corroborated.** The owner read
   **Funtouch OS 15** in Settings → About phone on 2026-12-20, matching `DEC-09`'s owner
   report. The system property reports `ro.vivo.os.name=vos` / `ro.vivo.os.version=6.0`,
   which is vivo's **internal** skin versioning and does **not** share a numbering series
   with the Funtouch marketing label. Both readings are from the device and both are
   recorded; neither contradicts the other. **Do not infer the marketing label from the
   property, or the property from the label** — on this device they differ by design.
   The Android *release* is independently 15 from `ro.build.version.release`.

## What this does NOT establish

A device profile is **not** ASR proof, **not** app-compatibility proof, **not** latency or
thermal evidence, and **not** user acceptance. Exit code 0 means *the probe ran*. Nothing
has been installed on the device and the fixture has not been launched. `ASR-A0` service
capability (`isOnDeviceRecognitionAvailable`, `checkRecognitionSupport` for `vi-VN`) was
**not** queried — that is PoC-01 scope and was explicitly out of scope for this run.

**`Q-08` remains `open`.** It resolves only when the owner reviews this evidence, and never
by an exit code.

---

# Fixture install — S-00 (owner-approved, 2026-12-20)

The owner explicitly approved installing the debug fixture on the Y04 in session. Installed
with `adb install` (no `-r`, no downgrade, no `pm grant`, no permission automation).

| Fact | Value | Source |
|---|---|---|
| Package | `vn.alobanghe.poc` | from `pm list packages` |
| Version | `0.1.0-poc-fixture` (versionCode 1) | from `dumpsys package` |
| APK SHA-256 | `b9b450c0d7dff713b4016ca6b484979939d15176fb625b61623662f50ba03f5b` | computed host-side |
| Selected ABI | **`arm64-v8a`** | from `dumpsys package` |
| minSdk / targetSdk as installed | 29 / 35 | from `dumpsys package` |
| Runtime permissions granted | **none** | from `dumpsys package` |
| Service components | **none** | from `dumpsys package` |
| Launch state at time of writing | `notLaunched=true` | from `dumpsys package` |

`adb install` reported `Success`. The 64-bit ABI was selected on the real device,
independently confirming the ABI finding above.

## Manifest nuance — source vs. shipped

`tools/validate_repo.py` asserts **zero `uses-permission`** in
`app/src/main/AndroidManifest.xml`, and that assertion holds. The **merged** manifest that
actually ships contains exactly one:

```
<permission android:name="vn.alobanghe.poc.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"
            android:protectionLevel="signature" />
<uses-permission android:name="vn.alobanghe.poc.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION" />
```

Traced via the manifest-merger report to **`androidx.core:core:1.13.1`**. It is
`signature`-level and scoped to the app's own `applicationId`; it exists so
`ContextCompat.registerReceiver` can register a non-exported dynamic receiver. **It grants
no device capability** — no microphone, no network, no storage, no identifiers.

Verified as shipped: **no `android.permission.*` is requested at all**, and there is no
`RECORD_AUDIO`, no `INTERNET`, and no accessibility service. One component,
`androidx.profileinstaller.ProfileInstallReceiver`, is exported but **guarded by**
`android:permission="android.permission.DUMP"`, which only the shell/system holds — that is
a restriction on callers, not a capability the app requests.

**Governance note:** the validator checks the *source* manifest; the *merged* manifest is
what reaches the device. For S-00 the difference is benign and fully accounted for above.
Any future permission claim should be checked against the merged manifest, not only the
source. Recorded as a known gap, not silently fixed.

## Still outstanding for S-00

The fixture has **not been launched**. `S-00.acceptance_method` requires a manual launch and
screenshot reviewed by the owner, and the owner's Settings → About phone read to resolve the
vendor OS label. `Q-08` remains `open`; `S-00` remains `blocked` pending owner acceptance.

---

# Fixture launch — S-00 (owner-performed, 2026-12-20)

The owner manually launched the fixture on the physical Y04 and reported that it
**"looks ok"**.

| Fact | Value | Source |
|---|---|---|
| `notLaunched` | `false` (was `true` immediately after install) | from `dumpsys package` |
| `stopped` | `false` | from `dumpsys package` |
| Crash-buffer entries for the package | **0** | from `adb logcat -d -b crash` |
| Owner visual verdict | "looks ok" | owner statement |

So the fixture **launched on the real device and did not crash** — that much is
ADB-corroborated, not merely reported.

## What this launch does and does not establish

**Establishes:** the APK installs, launches and runs on a real Vivo Y04 (Android 15 / API 35
/ `arm64-v8a` / 4 GB / 320 dp / font scale 1.3) without crashing, on the Technology Baseline
v1.2 toolchain.

**Does NOT establish:**

- **This is not owner acceptance of `S-00`.** "Looks ok" is an informal visual confirmation,
  not a sign-off. `S-00` is accepted only by an explicit owner decision.
- **This is not a `UX-G01..G08` result.** No structured accessibility review was performed
  against `docs/AloBaNghe_03_*`. In particular `UX-G02` (the fail-safe
  `OTHER`/`UNKNOWN`-always-large invariant) was **not** formally evaluated, and the fixture's
  known S-05 debt — zero `semantics`, zero `contentDescription`, colour-only speaker cues,
  unverified contrast literals, no dark or high-contrast theme, no `values-vi` — is
  untouched and unmeasured.
- **No screenshot was captured.** `S-00.acceptance_method` names a screenshot; none exists.
  A screenshot of the owner's device was not taken because it was not requested.
- **This is not ASR, speaker-verification, latency, thermal or call-compatibility
  evidence.** None of those were exercised. The fixture captures no audio and holds no
  permissions.
- **`Q-08` is not resolved by this.** `ASR-A0` service capability remains unqueried
  (PoC-01 scope), and Q-08 resolves only on explicit owner review.
