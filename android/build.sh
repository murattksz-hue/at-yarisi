#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sdk="${ANDROID_HOME:?Android SDK gerekli}"
tools="${BUILD_TOOLS:-$sdk/build-tools/35.0.0}"
platform="${ANDROID_JAR:-$sdk/platforms/android-35/android.jar}"
work=$(mktemp -d)
mkdir "$work/classes"
assets=web
# Private offline data stay local. Rebuild using the signed 0.51 package
# with ATANALIZ_DATA_APK=/absolute/path/AtAnaliz051.apk bash build.sh
if [ -n "${ATANALIZ_DATA_APK:-}" ]; then
 assets="$work/assets"
 mkdir "$assets"
 cp web/* "$assets/"
 python3 - "$ATANALIZ_DATA_APK" "$assets" <<'PYDATA'
import hashlib, pathlib, sys, zipfile
apk, dest = map(pathlib.Path,sys.argv[1:])
if hashlib.sha256(apk.read_bytes()).hexdigest() != '5b8df214a114edf75763214b6fef8331f7ca3223de0e4b582d3a165eb5ca5acb':
    raise SystemExit("AtAnaliz051.apk bütünlük kontrolü başarısız")
with zipfile.ZipFile(apk) as source:
    for name in ('archive.json','profiles.json','style-data.json','video.json','tekrar-2026-12-20.json'):
        (dest/name).write_bytes(source.read('assets/'+name))
PYDATA
fi
for file in archive.json profiles.json style-data.json video.json; do
 if [ ! -s "$assets/$file" ]; then
  echo "Eksik veri: $file. ATANALIZ_DATA_APK ile yerel AtAnaliz051.apk yolunu belirtin." >&2
  exit 1
 fi
done
if [ -n "${ECJ:-}" ]; then
 java -jar "$ECJ" -source 1.8 -target 1.8 -proc:none -bootclasspath "$platform" -d "$work/classes" src/*.java
else
 javac -source 8 -target 8 -bootclasspath "$platform" -d "$work/classes" src/*.java
fi
"$tools/d8" --min-api 26 --lib "$platform" --output "$work" "$work"/classes/tr/atanaliz/mobil/*.class
"$tools/aapt" package -f -M AndroidManifest.xml -I "$platform" -S res -A "$assets" -F "$work/plain.apk"
(cd "$work" && "$tools/aapt" add plain.apk classes.dex)
"$tools/zipalign" -f 4 "$work/plain.apk" "$work/aligned.apk"
"$tools/apksigner" sign --v4-signing-enabled false --ks "${KEYSTORE:?}" --ks-pass env:KS_PASS --out "${OUTPUT:-AtAnaliz.apk}" "$work/aligned.apk"
"$tools/apksigner" verify --verbose --print-certs "${OUTPUT:-AtAnaliz.apk}"
