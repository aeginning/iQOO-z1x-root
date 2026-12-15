#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

ANDROID_HOME="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$HOME/Android/Sdk}}"
BUILD_TOOLS_VERSION="${BUILD_TOOLS_VERSION:-35.0.0}"
PLATFORM_VERSION="${PLATFORM_VERSION:-30}"
BT="$ANDROID_HOME/build-tools/$BUILD_TOOLS_VERSION"
ANDROID_JAR="$ANDROID_HOME/platforms/android-$PLATFORM_VERSION/android.jar"
AAPT2="$BT/aapt2"
ZIPALIGN="$BT/zipalign"
R8_VERSION="${R8_VERSION:-8.9.35}"
SHIZUKU_VERSION="${SHIZUKU_VERSION:-13.1.5}"
DEPS="$ROOT/.build-deps"
OUT="$ROOT/out"
GEN="$ROOT/gen"

need_file() { [[ -f "$1" ]] || { echo "Missing build dependency: $1" >&2; exit 1; }; }
need_file "$ANDROID_JAR"; need_file "$AAPT2"; need_file "$ZIPALIGN"; command -v javac >/dev/null; command -v java >/dev/null; command -v curl >/dev/null
command -v unzip >/dev/null; command -v zip >/dev/null

mkdir -p "$DEPS" "$OUT"
rm -rf "$GEN" "$OUT"/*
mkdir -p "$GEN/compiled" "$GEN/java" "$GEN/classes" "$GEN/dex"

fetch_aar() {
  local artifact="$1"
  local aar="$DEPS/${artifact}-${SHIZUKU_VERSION}.aar"
  local jar="$DEPS/${artifact}-${SHIZUKU_VERSION}.jar"
  if [[ ! -s "$jar" ]]; then
    curl --fail --location --retry 3 "https://repo.maven.apache.org/maven2/dev/rikka/shizuku/${artifact}/${SHIZUKU_VERSION}/${artifact}-${SHIZUKU_VERSION}.aar" -o "$aar"
    unzip -p "$aar" classes.jar > "$jar"
  fi
  need_file "$jar"
}

echo "[1/7] Download Shizuku libraries and R8"
fetch_aar api; fetch_aar provider; fetch_aar aidl; fetch_aar shared
R8_JAR="$DEPS/r8-${R8_VERSION}.jar"
if [[ ! -s "$R8_JAR" ]]; then
  curl --fail --location --retry 3 "https://dl.google.com/dl/android/maven2/com/android/tools/r8/${R8_VERSION}/r8-${R8_VERSION}.jar" -o "$R8_JAR"
fi
CP="$ANDROID_JAR:$DEPS/api-${SHIZUKU_VERSION}.jar:$DEPS/provider-${SHIZUKU_VERSION}.jar:$DEPS/aidl-${SHIZUKU_VERSION}.jar:$DEPS/shared-${SHIZUKU_VERSION}.jar"

echo "[2/7] Compile resources"
[[ -d app/res ]] || { echo "Missing app/res. Extract the source archive before building." >&2; exit 1; }
[[ -f app/AndroidManifest.xml ]] || { echo "Missing app/AndroidManifest.xml." >&2; exit 1; }
"$AAPT2" compile --dir app/res -o "$GEN/compiled/"
echo "[3/7] Link APK resources"
"$AAPT2" link -o "$OUT/base.apk" -I "$ANDROID_JAR" --manifest app/AndroidManifest.xml -A app/assets --java "$GEN/java" --min-sdk-version 24 --target-sdk-version 34 --auto-add-overlay "$GEN"/compiled/*.flat
echo "[4/7] Compile Java"
find app/src "$GEN/java" -name '*.java' -print0 | xargs -0 javac -source 8 -target 8 -encoding UTF-8 -nowarn -cp "$CP" -d "$GEN/classes"
echo "[5/7] D8"
mapfile -d '' CLASS_FILES < <(find "$GEN/classes" -name '*.class' -print0)
java -cp "$R8_JAR" com.android.tools.r8.D8 --release --min-api 24 --lib "$ANDROID_JAR" --output "$GEN/dex" "${CLASS_FILES[@]}" "$DEPS/api-${SHIZUKU_VERSION}.jar" "$DEPS/provider-${SHIZUKU_VERSION}.jar" "$DEPS/aidl-${SHIZUKU_VERSION}.jar" "$DEPS/shared-${SHIZUKU_VERSION}.jar"

cp "$OUT/base.apk" "$OUT/unsigned.apk"
(cd "$GEN/dex" && zip -q -X "$OUT/unsigned.apk" *.dex)
if [[ -d app/jniLibs ]]; then
  mkdir -p "$GEN/native/lib"
  cp -a app/jniLibs/* "$GEN/native/lib/"
  (cd "$GEN/native" && zip -q -X -r "$OUT/unsigned.apk" lib)
fi
echo "[6/7] Align"
"$ZIPALIGN" -f 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
echo "[7/7] Publish unsigned APK (no signing key is generated or stored)"
cp "$OUT/aligned.apk" "$OUT/Unlock-MaterialYou-unsigned.apk"
echo "Unsigned APK: $OUT/Unlock-MaterialYou-unsigned.apk"
