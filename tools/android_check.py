#!/usr/bin/env python3
"""Execute actual Gradle Android checks, or report blocked (no toolchain)."""
from pathlib import Path
import os, re, shutil, subprocess, sys
# Technology Baseline v1.2 (DEC-12): Gradle floor 8.14.9; Gradle 9 is out of scope.
MIN_GRADLE=(8,14,9)
MAX_GRADLE_EXCLUSIVE=(9,0,0)
root=Path(__file__).resolve().parent.parent
wrapper=root/("gradlew.bat" if os.name=="nt" else "gradlew")
if wrapper.is_file():
    if not (root/"gradle/wrapper/gradle-wrapper.jar").is_file():
        sys.exit("BLOCKED: incomplete Gradle wrapper. Generate it using a trusted Gradle >=8.14.9,<9 install.")
    prefix=[str(wrapper)]
else:
    gradle=shutil.which("gradle")
    if not gradle:
        print("BLOCKED: Gradle wrapper or Gradle >=8.14.9,<9 not installed.",file=sys.stderr)
        sys.exit(2)
    prefix=[gradle]
if os.name=="nt" and prefix[0].lower().endswith((".bat",".cmd")):
    # cwd/argv are fixed; no shell interpolation of user data.
    prefix=["cmd.exe","/d","/c",*prefix]
try:
    version=subprocess.run([*prefix,"--version"],cwd=root,text=True,capture_output=True,timeout=90)
    found=re.search(r"^Gradle\s+(\d+)\.(\d+)(?:\.(\d+))?",version.stdout,re.M)
    actual=tuple(int(x or 0) for x in found.groups()) if found else None
    if version.returncode or actual is None or not (MIN_GRADLE<=actual<MAX_GRADLE_EXCLUSIVE):
        shown=".".join(map(str,actual)) if actual else "unknown"
        print("BLOCKED: Gradle "+shown+" rejected. Baseline v1.2 requires >=8.14.9 and <9 "
              "(8.11.1 is end-of-life; Gradle 9 needs a separate assessment).",file=sys.stderr)
        sys.exit(2)
    if not ((root/"local.properties").exists() or os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")):
        print("BLOCKED: configure SDK 35 in Android Studio or ANDROID_HOME.",file=sys.stderr)
        sys.exit(2)
    result=subprocess.run([*prefix,":app:assembleDebug",":app:testDebugUnitTest",":app:lintDebug","--console=plain"],cwd=root,timeout=900)
    sys.exit(result.returncode)
except (OSError,subprocess.TimeoutExpired):
    print("BLOCKED/FAILED: unable to run Gradle or command timed out; inspect environment/logs.",file=sys.stderr)
    sys.exit(2)
