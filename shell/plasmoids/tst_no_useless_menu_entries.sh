#!/bin/sh
# Right-clicking Raye's taskbar items must not offer "Configure ..." (none has a
# settings page of its own: Raye Settings does that) or "Show Alternatives...".
#   tst_no_useless_menu_entries.sh <shell/plasmoids directory>
set -eu
dir=$1
fail=0
for main in "$dir"/org.raye.*/contents/ui/main.qml; do
    grep -q 'Plasmoid.hasConfigurationInterface: false' "$main" \
        || { echo "FAIL: $main keeps the Configure entry"; fail=1; }
    grep -q 'Plasmoid.removeInternalAction("alternatives")' "$main" \
        || { echo "FAIL: $main keeps the Show Alternatives entry"; fail=1; }
done
[ "$fail" -eq 0 ] && echo "ok: no Configure or Show Alternatives entry on Raye's plasmoids"
exit "$fail"
