#!/usr/bin/env bash
set -euo pipefail
APK="${1:-/home/ubuntu/Downloads/metatrader4.apk}"
ROOT="${2:-/home/ubuntu/mt4_decompiled}"
printf '%s\n' '## APK hash and size'
sha256sum "$APK"
stat -c '%s bytes  %n' "$APK"
printf '%s\n' '## ZIP inventory'
unzip -l "$APK" | tail -n 5
printf '%s\n' '## Extraction counts'
for p in "$ROOT/smali" "$ROOT/source/sources" "$ROOT/source/resources" "$ROOT/apk_unpacked"; do
  if [ -d "$p" ]; then printf '%s\t' "$p"; find "$p" -type f | wc -l; fi
done
printf '%s\n' '## Native hashes'
find "$ROOT/apk_unpacked/lib" -type f -name '*.so' -print0 | sort -z | xargs -0 sha256sum
printf '%s\n' '## Decompiled manifest hash'
sha256sum "$ROOT/source/resources/AndroidManifest.xml"
printf '%s\n' '## JADX error marker'
grep -n 'count: 7' "$ROOT/native_analysis/jadx.log" || true
