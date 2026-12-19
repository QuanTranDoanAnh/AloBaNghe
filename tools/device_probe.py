#!/usr/bin/env python3
"""Read-only ADB probe for a user-authorized Android device; no real serial in output."""
import argparse
import datetime
import json
import re
import shutil
import subprocess
from pathlib import Path

def run_adb(adb, args, optional=False):
    try:
        p=subprocess.run([adb,*args],text=True,encoding="utf-8",errors="replace",
                         capture_output=True,timeout=15,check=False)
    except (OSError,subprocess.TimeoutExpired):
        if optional:
            return None
        raise RuntimeError("ADB unavailable or timed out") from None
    if p.returncode != 0:
        if optional:
            return None
        raise RuntimeError("ADB command failed; check authorized device and cable")
    return p.stdout.strip()

def choose_device(adb, requested=None):
    stdout=run_adb(adb,["devices"])
    entries=[]
    for line in stdout.splitlines():
        if "\t" in line and not line.startswith("List"):
            serial,status=line.split("\t",1)
            entries.append((serial,status.strip()))
    if requested:
        entries=[(s,t) for s,t in entries if s==requested]
    if len(entries)!=1 or entries[0][1]!="device":
        raise RuntimeError("Connect exactly one authorized device (or select --serial). Check USB debugging; no device/unauthorized/multiple.")
    return entries[0][0]

def probe(adb, serial=None):
    target=choose_device(adb,serial)
    def shell(*cmd,optional=True):
        return run_adb(adb,["-s",target,"shell",*cmd],optional=optional)
    props={}
    for key in ("ro.product.manufacturer","ro.product.model","ro.build.version.release",
                "ro.build.version.sdk","ro.build.display.id","ro.build.fingerprint",
                "ro.product.cpu.abilist","ro.product.cpu.abilist64","ro.product.cpu.abilist32",
                "ro.vivo.os.version","ro.vivo.os.name"):
        props[key]=shell("getprop",key) or None
    mem=shell("cat","/proc/meminfo") or ""
    mm=re.search(r"^MemTotal:\s*(\d+)\s*kB",mem,re.M)
    df=shell("df","-k","/data") or ""
    free=None
    for line in reversed(df.splitlines()):
        fields=line.split()
        if len(fields)>=6 and fields[-1]=="/data" and fields[-3].isdigit():
            free=int(fields[-3]); break
    battery={}
    bat=shell("dumpsys","battery") or ""
    for key in ("level","temperature","status","scale"):
        match=re.search(r"^\s*"+key+r":\s*(-?\d+)\s*$",bat,re.M)
        if match: battery[key]=int(match.group(1))
    if not props["ro.product.model"] or not props["ro.build.version.sdk"] or not props["ro.product.cpu.abilist"] or not mm:
        raise RuntimeError("Required model/API/ABI/RAM unavailable; device gate blocked")
    return {"format":"alobanghe.device_profile.v1",
            "collected_at_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "evidence_class":"ADB_DEVICE_PROBE_ONLY","properties":props,"mem_total_kib":int(mm.group(1)),
            "data_available_kib":free,"display_size":shell("wm","size"),
            "display_density":shell("wm","density"),"font_scale":shell("settings","get","system","font_scale"),
            "battery":battery,
            "notes":"No serial, IMEI or accounts stored. Confirm Funtouch version in Settings manually. Device profile is not ASR or app compatibility proof. Build fingerprint may be sensitive; keep local and redact before sharing."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--serial",help="Only to select user-authorized device; not stored")
    p.add_argument("--out",required=True,type=Path)
    args=p.parse_args()
    try:
        adb=shutil.which("adb")
        if not adb:
            raise RuntimeError("adb not found. Install Android Platform Tools and add to PATH.")
        report=probe(adb,args.serial)
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print("ADB probe saved; manually confirm Funtouch OS version. Not a device performance PASS.")
    except (OSError,RuntimeError) as exc:
        p.exit(2,f"BLOCKED: {exc}\n")
if __name__=="__main__":
    main()
