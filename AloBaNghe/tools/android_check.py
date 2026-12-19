#!/usr/bin/env python3
"""Execute actual Gradle Android checks, or report blocked (no toolchain)."""
from pathlib import Path
import os, shutil, subprocess, sys
root=Path(__file__).resolve().parent.parent
wrapper=root/("gradlew.bat" if os.name=="nt" else "gradlew")
if wrapper.is_file():
    if not (root/"gradle/wrapper/gradle-wrapper.jar").is_file():
        sys.exit("BLOCKED: incomplete Gradle wrapper. Generate it using a trusted Gradle 8.11.1 install.")
    prefix=[str(wrapper)]
else:
    gradle=shutil.which("gradle")
    if not gradle:
        print("BLOCKED: Gradle wrapper or Gradle 8.11.1 not installed.",file=sys.stderr)
        sys.exit(2)
    prefix=[gradle]
if os.name=="nt" and prefix[0].lower().endswith((".bat",".cmd")):
    # cwd/argv are fixed; no shell interpolation of user data.
    prefix=["cmd.exe","/d","/c",*prefix]
try:
    version=subprocess.run([*prefix,"--version"],cwd=root,text=True,capture_output=True,timeout=90)
    if version.returncode or "Gradle 8.11.1" not in version.stdout:
        print("BLOCKED: Gradle 8.11.1 version not confirmed. Use pinned version.",file=sys.stderr)
        sys.exit(2)
    if not ((root/"local.properties").exists() or os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")):
        print("BLOCKED: configure SDK 35 in Android Studio or ANDROID_HOME.",file=sys.stderr)
        sys.exit(2)
    result=subprocess.run([*prefix,":app:assembleDebug",":app:testDebugUnitTest",":app:lintDebug","--console=plain"],cwd=root,timeout=900)
    sys.exit(result.returncode)
except (OSError,subprocess.TimeoutExpired):
    print("BLOCKED/FAILED: unable to run Gradle or command timed out; inspect environment/logs.",file=sys.stderr)
    sys.exit(2)
