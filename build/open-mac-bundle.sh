#!/bin/bash
set -eu
if (($#)); then
 for path in "$@"; do /usr/local/bin/frameos-universal-open "$path" & done
else
 exec /usr/local/bin/frameos-mac-bridge
fi
