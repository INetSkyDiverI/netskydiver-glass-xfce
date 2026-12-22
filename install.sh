#!/bin/bash
set -euo pipefail
project=$(cd "$(dirname "$0")" && pwd)
share=${XDG_DATA_HOME:-$HOME/.local/share}
bin=$HOME/.local/bin
name=NetSkyDiver-Glass-XFCE
install -d "$share/themes/$name" "$share/icons/$name" "$share/fonts/$name" "$share/netskydiver-glass-xfce" "$bin"
cp -r "$project/theme/." "$share/themes/$name/"
cp -r "$project/icons/." "$share/icons/$name/"
cp -r "$project/fonts/." "$share/fonts/$name/"
cp -r "$project/wallpapers" "$project/profile" "$share/netskydiver-glass-xfce/"
install -m 644 "$project/packaging/menu_icons.py" "$share/netskydiver-glass-xfce/"
install -m 755 "$project/packaging/netskydiver-glass-xfce" "$bin/"
if command -v gtk-update-icon-cache >/dev/null; then gtk-update-icon-cache -f "$share/icons/$name"; fi
if command -v fc-cache >/dev/null; then fc-cache -f "$share/fonts/$name"; fi
if [[ ${1:-} == --apply ]]; then shift; "$bin/netskydiver-glass-xfce" apply "$@"; else printf 'Installed. Run %s apply to activate.\n' "$bin/netskydiver-glass-xfce"; fi
