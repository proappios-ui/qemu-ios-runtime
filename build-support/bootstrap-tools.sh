#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
# Native GLib code generators and gettext (msgfmt) are prerequisites, as in UTM.
python3 -m venv tools
tools/bin/python -m pip install -r host-python-lock.txt
if [[ ! -x host/bin/bison ]]; then
    shasum -a 256 -c bison-source-sha256.txt
    tar -xf bison-3.8.2.tar.xz
    (cd bison-3.8.2 && ./configure --prefix="$PWD/../host" && make -j4 && make install)
fi
