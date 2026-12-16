#!/usr/bin/env python3
from pathlib import Path
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
OLD = "com.unlock.tool"
NEW = "com.qqmahua.root"
ANDROID = "{http://schemas.android.com/apk/res/android}"

manifest = APP / "AndroidManifest.xml"
if not manifest.is_file():
    raise SystemExit("AndroidManifest.xml not found")

# Update every source/resource reference so the generated R class and Java packages agree.
for path in APP.rglob("*"):
    if not path.is_file() or path.suffix.lower() not in {
        ".java", ".kt", ".xml", ".txt", ".properties", ".json", ".pro"
    }:
        continue
    try:
        source = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        continue
    updated = source.replace(OLD, NEW)
    if updated != source:
        path.write_text(updated, encoding="utf-8")

# Rename source directories to match the new Java package.
for path in sorted((p for p in (APP / "src").rglob("*.java") if p.is_file()), key=lambda p: len(p.parts), reverse=True):
    rel = path.relative_to(APP / "src").as_posix()
    new_rel = rel.replace("com/unlock/tool", "com/qqmahua/root")
    if new_rel != rel:
        target = APP / "src" / new_rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(path), str(target))
for directory in sorted((p for p in (APP / "src").rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
    try:
        directory.rmdir()
    except OSError:
        pass

# Set the installed package, launcher label, and launcher artwork.
tree = ET.parse(manifest)
root = tree.getroot()
root.set("package", NEW)
application = root.find("application")
if application is None:
    raise SystemExit("AndroidManifest.xml has no application element")
application.set(ANDROID + "label", "RE")
application.set(ANDROID + "icon", "@drawable/re_launcher")
if ANDROID + "roundIcon" in application.attrib:
    application.set(ANDROID + "roundIcon", "@drawable/re_launcher")
ET.indent(tree, space="    ")
tree.write(manifest, encoding="utf-8", xml_declaration=True)

# Re-encode the uploaded artwork as a conventional JPEG resource. This avoids
# an AAPT2 native crash seen while compiling the indexed PNG variant.
icon_source = ROOT / "branding" / "re-icon.png"
if not icon_source.is_file():
    raise SystemExit("branding/re-icon.png is missing")
convert = shutil.which("convert")
if not convert:
    raise SystemExit("ImageMagick 'convert' is required to normalize the launcher icon")
icon_target = APP / "res" / "drawable-nodpi" / "re_launcher.jpg"
icon_target.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(
    [convert, str(icon_source), "-resize", "256x256", "-strip", "-quality", "90", str(icon_target)],
    check=True,
)
if not icon_target.is_file() or icon_target.stat().st_size == 0:
    raise SystemExit("Launcher icon conversion failed")

check = ET.parse(manifest).getroot()
if check.get("package") != NEW:
    raise SystemExit("Package ID update verification failed")
if check.find("application").get(ANDROID + "label") != "RE":
    raise SystemExit("App label update verification failed")
print("Branding applied: label=RE package=com.qqmahua.root icon=branding/re-icon.png (normalized JPEG resource)")
