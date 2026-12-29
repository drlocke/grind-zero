#!/bin/sh
# Build the complete site: web/build.sh <out dir> <arguments of build_site.py>     needs python3, npm and tar
set -eu
HERE=$(cd "$(dirname "$0")" && pwd); OUT=$1; shift
ESP_WEB_TOOLS=10.5.2
mkdir -p "$OUT/vendor/esp-web-tools"
T=$(mktemp -d)
(cd "$T" && npm pack --silent "esp-web-tools@$ESP_WEB_TOOLS" >/dev/null && tar -xzf ./*.tgz)
cp -R "$T/package/dist/web/." "$OUT/vendor/esp-web-tools/"
cp "$T/package/LICENSE" "$OUT/vendor/esp-web-tools/LICENSE" 2>/dev/null || true
rm -rf "$T"
python3 "$HERE/build_site.py" "$OUT" "$@"
