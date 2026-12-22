#!/bin/sh
# Screens plugged in and out while plasmashell runs, on a real Raye session
# (a VM is enough). By hand, as the signed-in user, not by ctest: it needs
# KWin, Plasma and krfb (krfb-virtualmonitor adds a real screen to KWin,
# the way a monitor being plugged in does).
#
#   sh screen-hotplug.sh            plug, unplug, plug again, check the shell
#   sh screen-hotplug.sh --crash    also crash plasmashell at each change, as
#                                   a shell that fails on a new screen does
#
# Passes ("all good", exit 0) when, at the end, plasmashell runs, answers
# on D-Bus and has a desktop on every screen. With --crash it fails
# without raye-restart.conf: systemd gives up after the third crash in a
# minute and the desktop stays black.
set -u
CRASH=${1:-}
PORT=5931
step() { echo "== $*"; }
fail() { echo "FAIL: $*"; pkill -x krfb-virtualmon 2>/dev/null; exit 1; }

command -v krfb-virtualmonitor >/dev/null || fail "krfb-virtualmonitor missing (apt install krfb)"
pgrep -x plasmashell >/dev/null || fail "plasmashell is not running before the test"

shell_up() {
    i=0
    while [ $i -lt "${1:-60}" ]; do
        if pgrep -x plasmashell >/dev/null &&
            qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript 'print(desktops().length)' >/dev/null 2>&1; then
            return 0
        fi
        i=$((i + 1))
        sleep 1
    done
    return 1
}

crash() {
    [ "$CRASH" = "--crash" ] || return 0
    p=$(pgrep -x plasmashell) || return 0
    kill -SEGV "$p"
    # the next change comes once the shell is back, as with a screen that
    # keeps coming and going
    i=0
    while [ $i -lt 40 ] && [ "$(pgrep -x plasmashell)" = "$p" ]; do i=$((i + 1)); sleep 0.5; done
    sleep 2
}

screens() { kscreen-doctor -o 2>/dev/null | grep -c '^.*Output:'; }

plug() {
    krfb-virtualmonitor --resolution 1920x1080 --name "RayeTest$1" --password raye-test --port $PORT >/dev/null 2>&1 &
    sleep 6
    # right of the other screens, not over them: Plasma gives a screen that
    # mirrors another no desktop of its own
    x=$(kscreen-doctor -o 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' |
        awk '/Geometry:/ { split($2, at, ","); split($3, size, "x"); e = at[1] + size[1]; if (e > m) m = e } END { print m + 0 }')
    kscreen-doctor "output.Virtual-RayeTest$1.position.$x,0" >/dev/null 2>&1
    sleep 3
}

before=$(screens)
for round in 1 2; do
    step "plug a screen ($round)"
    plug $round
    [ "$(screens)" -gt "$before" ] || fail "KWin did not get the new screen"
    crash
    step "unplug it ($round)"
    pkill -x krfb-virtualmon
    sleep 5
    crash
done
step "plug it once more"
plug 3
crash

step "the shell is back"
shell_up 90 || fail "plasmashell is gone: $(systemctl --user show plasma-plasmashell -p ActiveState,Result --value | tr '\n' ' ')"
n=$(qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript \
    'var n = 0; var d = desktops(); for (var i = 0; i < d.length; ++i) if (d[i].screen >= 0) ++n; print(n)' 2>/dev/null | tr -dc 0-9)
s=$(screens)
pkill -x krfb-virtualmon
[ "${n:-0}" -ge "$s" ] || fail "only ${n:-0} desktops for $s screens"
echo "all good"
