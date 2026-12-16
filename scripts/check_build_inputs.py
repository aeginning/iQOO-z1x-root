#!/usr/bin/env python3
"""Fail fast when the packaged Android project inputs are incomplete or ABI-mismatched."""
from pathlib import Path
import struct
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
MANIFEST = APP / "AndroidManifest.xml"
ANDROID_URI = "http://schemas.android.com/apk/res/android"
ANDROID = "{" + ANDROID_URI + "}"
PACKAGE = "com.qqmahua.root"

def fail(message: str) -> None:
    raise SystemExit("Build input validation failed: " + message)

def require_file(path: Path) -> None:
    if not path.is_file() or path.stat().st_size == 0:
        fail(f"missing or empty file: {path.relative_to(ROOT)}")

def require_arm64_elf(path: Path) -> None:
    require_file(path)
    with path.open("rb") as stream:
        header = stream.read(20)
    if len(header) < 20 or header[:4] != b"\x7fELF":
        fail(f"not an ELF binary: {path.relative_to(ROOT)}")
    if header[4] != 2 or header[5] != 1:
        fail(f"expected ELF64 little-endian: {path.relative_to(ROOT)}")
    machine = struct.unpack("<H", header[18:20])[0]
    if machine != 183:
        fail(f"expected AArch64 ELF (e_machine=183), got {machine}: {path.relative_to(ROOT)}")

require_file(MANIFEST)
manifest = ET.parse(MANIFEST).getroot()
if manifest.get("package") != PACKAGE:
    fail("final manifest package ID does not match app source package")
application = manifest.find("application")
if application is None:
    fail("manifest has no application element")
activities = [
    node for node in application.findall("activity")
    if node.get(ANDROID + "name") == ".MainActivity"
]
if len(activities) != 1 or activities[0].get(ANDROID + "exported") != "true":
    fail("launcher MainActivity must be uniquely registered and exported")
permissions = {
    node.get(ANDROID + "name") for node in manifest.findall("uses-permission")
}
if "android.permission.POST_NOTIFICATIONS" not in permissions:
    fail("POST_NOTIFICATIONS is missing from the final manifest")
receivers = [
    node for node in application.findall("receiver")
    if node.get(ANDROID + "name") == ".PairCodeReceiver"
]
if len(receivers) != 1 or receivers[0].get(ANDROID + "exported") != "false":
    fail("PairCodeReceiver must be uniquely registered and private")
receiver_actions = {
    action.get(ANDROID + "name")
    for receiver in receivers
    for intent_filter in receiver.findall("intent-filter")
    for action in intent_filter.findall("action")
}
if PACKAGE + ".SUBMIT_PAIR_CODE" not in receiver_actions:
    fail("RemoteInput action does not match the branded package")

main_java = APP / "src" / "com" / "qqmahua" / "root" / "MainActivity.java"
receiver_java = APP / "src" / "com" / "qqmahua" / "root" / "PairCodeReceiver.java"
require_file(main_java)
require_file(receiver_java)
if not main_java.read_text(encoding="utf-8").startswith(f"package {PACKAGE};"):
    fail("MainActivity Java package does not match manifest")
if not receiver_java.read_text(encoding="utf-8").startswith(f"package {PACKAGE};"):
    fail("PairCodeReceiver Java package does not match manifest")

assets = APP / "assets"
required_elfs = [
    "adb",
    "gl12_k30pro",
    "gl12_k40",
    "gl12_k40s",
    "gl12_k40s110",
    "gl12_k40s14",
    "kernelsu-munch.ko",
    "kernelsu-munch110.ko",
    "kernelsu-munch14.ko",
    "kernelsu-thyme.ko",
]
for name in required_elfs:
    require_arm64_elf(assets / name)
require_arm64_elf(APP / "jniLibs" / "arm64-v8a" / "libgl12.so")
require_file(assets / "ksu-setup.sh")
if not (assets / "ksu-setup.sh").read_text(encoding="utf-8").startswith("#!/system/bin/sh"):
    fail("ksu-setup.sh has an unexpected interpreter")

native_sources = [
    "gl12.c", "gl12_jni.c", "gl12_k40s.c",
    "gl12_k40s110.c", "gl12_k40s14.c", "gl12_lmi.c",
    "gl12_v5.c", "probe5.c",
]
for name in native_sources:
    require_file(ROOT / "c" / name)

print("Build input validation passed: manifest, package, RemoteInput receiver, required assets and AArch64 ABI.")
print("Note: C sources are present but are not compiled by the current build workflow; bundled native payloads remain prebuilt.")
