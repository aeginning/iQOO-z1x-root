#!/usr/bin/env python3
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
OLD = "com.unlock.tool"
NEW = "com.qqmahua.root"
ANDROID = "{http://schemas.android.com/apk/res/android}"

manifest = APP / "AndroidManifest.xml"
if not manifest.is_file():
    raise SystemExit("AndroidManifest.xml not found")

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

ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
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

# Copy the pre-normalized JPEG derived directly from the uploaded icon.
icon_source = ROOT / "branding" / "re-icon.jpg"
if not icon_source.is_file():
    raise SystemExit("branding/re-icon.jpg is missing")
icon_target = APP / "res" / "drawable-nodpi" / "re_launcher.jpg"
icon_target.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(icon_source, icon_target)

check = ET.parse(manifest).getroot()
if check.get("package") != NEW:
    raise SystemExit("Package ID update verification failed")
if check.find("application").get(ANDROID + "label") != "RE":
    raise SystemExit("App label update verification failed")
if not icon_target.is_file() or icon_target.stat().st_size == 0:
    raise SystemExit("Launcher icon copy failed")

permission_names = [item.get(ANDROID + "name") for item in check.findall("uses-permission")]
if "android.permission.POST_NOTIFICATIONS" not in permission_names:
    raise SystemExit("POST_NOTIFICATIONS permission was lost during branding")
app_check = check.find("application")
receiver_nodes = [item for item in app_check.findall("receiver")
                  if item.get(ANDROID + "name") == ".PairCodeReceiver"] if app_check is not None else []
if len(receiver_nodes) != 1 or receiver_nodes[0].get(ANDROID + "exported") != "false":
    raise SystemExit("PairCodeReceiver registration changed during branding")
receiver_actions = {
    action.get(ANDROID + "name")
    for item in receiver_nodes
    for intent_filter in item.findall("intent-filter")
    for action in intent_filter.findall("action")
}
if NEW + ".SUBMIT_PAIR_CODE" not in receiver_actions:
    raise SystemExit("Pair-code RemoteInput action does not match the branded package")

print("Branding applied: label=RE package=com.qqmahua.root icon=branding/re-icon.jpg")
