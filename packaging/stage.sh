#!/bin/bash
set -euo pipefail
project=$(cd "$(dirname "$0")/.." && pwd)
root=${1:?Specify a staging directory}
name=NetSkyDiver-Glass-XFCE
install -d "$root/usr/bin" "$root/usr/share/themes/$name" "$root/usr/share/icons/$name" \
    "$root/usr/share/fonts/TTF/$name" "$root/usr/share/netskydiver-glass-xfce" \
    "$root/usr/share/licenses/netskydiver-glass-xfce" "$root/usr/share/doc/netskydiver-glass-xfce"
install -m 755 "$project/packaging/netskydiver-glass-xfce" "$root/usr/bin/"
cp -r "$project/theme/." "$root/usr/share/themes/$name/"
cp -r "$project/icons/." "$root/usr/share/icons/$name/"
install -m 644 "$project"/fonts/*.ttf "$root/usr/share/fonts/TTF/$name/"
cp -r "$project/wallpapers" "$project/profile" "$root/usr/share/netskydiver-glass-xfce/"
install -m 644 "$project/packaging/menu_icons.py" "$root/usr/share/netskydiver-glass-xfce/"
install -m 644 "$project/LICENSE" "$project/fonts/OFL.txt" "$root/usr/share/licenses/netskydiver-glass-xfce/"
install -m 644 "$project/README.md" "$project/CREDITS.md" "$root/usr/share/doc/netskydiver-glass-xfce/"
