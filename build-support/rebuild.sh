#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
case "$PWD" in *' '*) echo 'Extract the source build kit to a path without spaces.' >&2; exit 1 ;; esac
export PATH="$PWD/host/bin:$PWD/tools/bin:/opt/homebrew/opt/gettext/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"
# Uses retained sources and stamp files to resume a successful component build.
NCPU="${NCPU:-4}" /bin/bash UTM-5.0.9-2/scripts/build-linux-symbols.sh -p ios-tci -a arm64 -x
python3 fixup-selected.py
python3 package-symbols.py
python3 audit-bindings.py
