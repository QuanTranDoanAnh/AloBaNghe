---
name: device-probe
description: Run the authorized, read-only ADB device probe against the owner's physical Vivo Y04 to capture real Android version, API level, ABI list, RAM, storage, display density and font scale as S-00 / Q-08 evidence. Use when asked to inspect, probe, or check the device, or to resolve Q-08.
---

# Device probe

The `device_probe` check of slice `S-00`, and the only sanctioned way to learn the real
device facts. `DEC-09` records Funtouch OS 15 as an **owner report**, not as proof of
Android version, API level or ABI. **Do not infer the OS from a storefront listing** — the
official Y04 VN page lists Android 14 / Funtouch 14, and the PoC spec says explicitly
*"do NOT assume 35"*.

## Purpose

Produce `evidence/private/device_profile.json` from a read-only ADB inspection of a device
whose owner has authorized it, so that `Q-08` can later be resolved on evidence rather than
assumption.

## Prerequisites — all of them

1. **Explicit owner authorization in this session.** The device belongs to a person. Ask;
   do not proceed on a standing assumption.
2. The owner has enabled Developer Options and USB debugging on the Y04, connected it to
   this trusted machine, and **manually accepted the RSA prompt**. You do not do this for
   them, and you never bypass it.
3. `adb` on PATH — verify with `adb version`.
4. Read `.claude/rules/privacy-security.md`.
5. **No root, no bypass, no permission-granting.** `adb root`, `adb remount`, `pm grant`,
   `appops`, `settings put`, `screenrecord` and `adb shell input` are denied in
   `.claude/settings.json` and must stay denied.

## Workflow

1. `adb devices -l` — expect **exactly one** entry with status `device`. Anything else
   (none, `unauthorized`, `offline`, or multiple without `--serial`) is **BLOCKED** with a
   clear message, not a workaround.
2. Run the probe:
   ```
   python3 tools/device_probe.py --out evidence/private/device_profile.json
   ```
   `--serial` exists only to *select* an owner-approved device among several; the script
   does not store it.
3. The probe is read-only. It captures selected system properties, actual SDK level, ABI
   list, `MemTotal`, free `/data`, display size and density, font scale, and battery. It
   performs **no install, no microphone access, and no app-data read**.
4. **Cross-check the vendor OS label manually** in Settings → About phone. The system
   property may differ from the marketing label. Record both; mark which came from where.
5. Report the facts that the design envelope depends on: actual Android release and API
   level, ABI list (a 64-bit SoC does **not** prove a 64-bit app ABI), physical RAM — the
   Y04 ships in 4GB and 6GB variants and the lower one is the design target — free private
   storage, dp/density (6.74in 720×1600 expected), and current font scale.
6. For the follow-on engine spike only, and only at API 31+: check
   `isOnDeviceRecognitionAvailable`, then `createOnDeviceSpeechRecognizer`, and
   `checkRecognitionSupport` for `vi-VN`. **No cloud fallback.** Below SDK 31, skip `ASR-A0`
   entirely. This is a capability read, not an implementation.
7. Remind the owner to **disable USB debugging afterwards**.

## Privacy constraints

- **Never capture or record** IMEI, serial, accounts, phone numbers, contacts, call logs,
  messages, or app data.
- The build fingerprint may be sensitive — keep it local and redact before sharing.
- `evidence/private/**` is gitignored **and `Read`-denied**: write the profile there, do not
  read it back into context, and never commit or upload it.
- Share only a redacted summary of the fields listed in step 5.

## Verification

- `adb devices -l` showed exactly one authorized device before the probe ran.
- The probe exited 0 and wrote the output file.
- `git check-ignore -v evidence/private/device_profile.json` confirms it is ignored.
- The reported model actually is a Vivo Y04. **A fallback device does not count as the Y04
  for gate `G0`** — if it is a different device, the probe is evidence about *that* device
  and `Q-08` stays open.
- Required fields are present; the script raises if model, API, ABI or RAM is unavailable,
  and that raise is a genuine BLOCKED state.

## Acceptance criteria

- Owner authorization was obtained and stated before any ADB command.
- Only read-only commands were run.
- No serial, IMEI, account or personal content appears anywhere in the output or report.
- The vendor OS label was cross-checked manually, and the source of each fact is labelled.
- **`Q-08` is reported as still `open`.** It resolves only when the owner reviews the real
  evidence — never by this skill, and never by an exit code.
- Exit code 0 is reported as "the probe ran", not as "the device is compatible".

## Expected evidence

`evidence/private/device_profile.json` (format `alobanghe.device_profile.v1`,
`evidence_class: ADB_DEVICE_PROBE_ONLY`), plus a redacted summary table:
manufacturer/model, Android release, API level, ABI list, MemTotal, free `/data`, display
size and density, font scale, battery level/temperature, and the manually-read Funtouch
version — each annotated as `from property` or `from Settings`.

**A device profile is not ASR proof, not app-compatibility proof, and not user acceptance.**
