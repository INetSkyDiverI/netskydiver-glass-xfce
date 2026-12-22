#!/bin/bash
set -euo pipefail
project=$(cd "$(dirname "$0")/.." && pwd)
# Run only from a new virtual display and an isolated session bus.
if [[ ${NETSKYDIVER_PREVIEW:-} != 1 ]]; then
    sandbox=$(mktemp -d /tmp/netskydiver-xfce-preview.XXXXXX)
    export HOME="$sandbox/home" XDG_CONFIG_HOME="$sandbox/config" XDG_DATA_HOME="$sandbox/data" XDG_STATE_HOME="$sandbox/state" XDG_CACHE_HOME="$sandbox/cache" XDG_RUNTIME_DIR="$sandbox/runtime"
    mkdir -p "$HOME/Desktop" "$XDG_CONFIG_HOME" "$XDG_DATA_HOME" "$XDG_STATE_HOME" "$XDG_CACHE_HOME" "$XDG_RUNTIME_DIR"
    chmod 700 "$XDG_RUNTIME_DIR"
    export NETSKYDIVER_PREVIEW_ROOT="$sandbox" GIO_USE_VFS=local GTK_USE_PORTAL=0
    trap 'rm -rf "$sandbox" || true' EXIT
    xvfb-run -a -s '-screen 0 1600x900x24' dbus-run-session -- env NETSKYDIVER_PREVIEW=1 "$0"
    exit
fi
sandbox=${NETSKYDIVER_PREVIEW_ROOT:?Missing preview root}
# The session bus and activated Xfconf daemon inherit the isolated directories.
dbus-update-activation-environment HOME XDG_CONFIG_HOME XDG_DATA_HOME XDG_STATE_HOME XDG_CACHE_HOME XDG_RUNTIME_DIR GIO_USE_VFS GTK_USE_PORTAL
export LANG=C.UTF-8
mkdir -p "$HOME/Desktop/Projects" "$HOME/Desktop/Documents"
printf 'NetSkyDiver Glass XFCE demo\n' > "$HOME/Desktop/Readme.txt"
cleanup() {
    xfce4-panel --quit >/dev/null 2>&1 || true
    for process in "${desktop_pid:-}" "${wm_pid:-}" "${settings_pid:-}"; do
        if [[ -n "$process" ]]; then kill "$process" 2>/dev/null || true; fi
    done
}
trap cleanup EXIT
xfsettingsd --no-daemon > "$sandbox/settings.log" 2>&1 & settings_pid=$!
xfwm4 --compositor=off > "$sandbox/wm.log" 2>&1 & wm_pid=$!
xfdesktop > "$sandbox/desktop.log" 2>&1 & desktop_pid=$!
sleep 5
xfconf-query -c xsettings -p /Net/ThemeName -n -t string -s Adwaita
xfconf-query -c xsettings -p /Net/IconThemeName -n -t string -s Adwaita
# Ensure the desktop uses a wallpaper property before installation.
xfconf-query -c xfce4-desktop -p /backdrop/screen0/monitorscreen/workspace0/last-image -n -t string -s /usr/share/backgrounds/xfce/xfce-blue.jpg || true
xfce4-panel --disable-wm-check > "$sandbox/panel.log" 2>&1 &
sleep 2
"$project/install.sh" --apply --panel
sleep 3
xfdesktop --reload || true
sleep 4
xfconf-query -c xsettings -p /Net/ThemeName | grep -Fx NetSkyDiver-Glass-XFCE
xfconf-query -c xsettings -p /Net/IconThemeName | grep -Fx NetSkyDiver-Glass-XFCE-Menu
xfconf-query -c xfce4-panel -p /panels | grep -Fx 2
import -window root "$project/screenshots/desktop.png"
xfce4-panel --plugin-event=applicationsmenu:popup:bool:true || true
sleep 1
import -window root "$project/screenshots/menu.png"
"$HOME/.local/bin/netskydiver-glass-xfce" restore
sleep 2
xfconf-query -c xsettings -p /Net/ThemeName | grep -Fx Adwaita
xfconf-query -c xsettings -p /Net/IconThemeName | grep -Fx Adwaita
"$project/uninstall.sh"
test ! -e "$XDG_DATA_HOME/themes/NetSkyDiver-Glass-XFCE"
printf 'Portable installation, apply, restore and uninstall successful.\n'
