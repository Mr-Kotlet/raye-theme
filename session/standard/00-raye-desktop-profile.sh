# Raye's Plasma after KDE Plasma (standard): this account's Raye taskbar,
# colours and shortcuts come back before Plasma reads a file. Sourced by
# every Plasma session from /etc/xdg; the standard one never sees it (its
# /etc/xdg leaves Raye's look out) and has switched the files itself.
if [ "${RAYE_PROFILE:-}" != standard ]; then
    "${RAYE_DESKTOP_PROFILE:-/usr/libexec/raye-desktop-profile}" use raye > /dev/null 2>&1
    # a value left in the user manager by a standard session goes too
    export RAYE_PROFILE=raye
fi
