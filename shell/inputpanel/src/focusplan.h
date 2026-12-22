// How the panel shares the keyboard with the window it opens over.
#pragma once

#include <QString>
#include <QtGlobal>

namespace FocusPlan
{
struct Opening {
    // the panel asks for the keyboard as it shows
    bool takesKeyboard;
};

// On Wayland the panel shows without the keyboard: the window under it
// stays active and keeps its own text field, and a pick pastes straight
// into that field. Apps such as Discord put the cursor back in their main
// box when their window becomes active again, so taking the keyboard
// would send the pick there. Only a press in the search box gives the
// panel the keyboard. Under X11 the panel takes it at once, as before.
Opening atOpen(bool wayland);

// After the panel hides: 0 when the window never lost the keyboard, else
// the time the window takes to get it back.
int pasteDelayMs(bool panelHadKeyboard);

// The script KWin runs at each opening. It reports the pointer and the
// active window, then, while it stays loaded, asks the panel to close when
// another window becomes active (a click elsewhere, Alt+Tab). The panel's
// own window (process `panelPid`) does not count.
QString kwinScript(qint64 panelPid);
}
