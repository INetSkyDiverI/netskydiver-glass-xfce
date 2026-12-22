#!/bin/bash
set -euo pipefail
share=${XDG_DATA_HOME:-$HOME/.local/share}
bin=$HOME/.local/bin
name=NetSkyDiver-Glass-XFCE
if [[ -x "$bin/netskydiver-glass-xfce" ]]; then "$bin/netskydiver-glass-xfce" restore; fi
rm -rf -- "$share/themes/$name" "$share/icons/$name" "$share/icons/$name-Menu" "$share/fonts/$name" "$share/netskydiver-glass-xfce"
rm -f -- "$bin/netskydiver-glass-xfce"
if command -v fc-cache >/dev/null; then fc-cache -f; fi
printf 'NetSkyDiver Glass XFCE removed.\n'
