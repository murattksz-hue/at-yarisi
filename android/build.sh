#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sdk="${ANDROID_HOME:?Android SDK gerekli}"
tools="${BUILD_TOOLS:-$sdk/build-tools/35.0.0}"
platform="${ANDROID_JAR:-$sdk/platforms/android-35/android.jar}"
work=$(mktemp -d)
mkdir "$work/classes"
if [ -n "${ECJ:-}" ]; then
 java -jar "$ECJ" -source 1.8 -target 1.8 -proc:none -bootclasspath "$platform" -d "$work/classes" src/MainActivity.java
else
 javac -source 8 -target 8 -bootclasspath "$platform" -d "$work/classes" src/MainActivity.java
fi
"$tools/d8" --min-api 26 --lib "$platform" --output "$work" "$work"/classes/tr/atanaliz/mobil/*.class
"$tools/aapt" package -f -M AndroidManifest.xml -I "$platform" -S res -A web -F "$work/plain.apk"
(cd "$work" && "$tools/aapt" add plain.apk classes.dex)
"$tools/zipalign" -f 4 "$work/plain.apk" "$work/aligned.apk"
"$tools/apksigner" sign --v4-signing-enabled false --ks "${KEYSTORE:?}" --ks-pass env:KS_PASS --out "${OUTPUT:-AtAnaliz.apk}" "$work/aligned.apk"
"$tools/apksigner" verify --verbose --print-certs "${OUTPUT:-AtAnaliz.apk}"
