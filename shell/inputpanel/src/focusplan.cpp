#include "focusplan.h"

namespace FocusPlan
{

Opening atOpen(bool wayland)
{
    return {!wayland};
}

int pasteDelayMs(bool panelHadKeyboard)
{
    return panelHadKeyboard ? 150 : 0;
}

QString kwinScript(qint64 panelPid)
{
    return QStringLiteral(
               "var target = workspace.activeWindow;\n"
               "var panelPid = %1;\n"
               "function tell(method) {\n"
               "    var args = [\"org.raye.InputPanel\", \"/InputPanel\", \"org.raye.InputPanel\", method]"
               ".concat(Array.prototype.slice.call(arguments, 1));\n"
               "    callDBus.apply(null, args);\n"
               "}\n"
               "tell(\"placeAt\", String(workspace.cursorPos.x), String(workspace.cursorPos.y),"
               " target ? String(target.resourceClass) : \"\");\n"
               "workspace.windowActivated.connect(function (w) {\n"
               "    if (!w || w === target || w.pid === panelPid)\n"
               "        return;\n"
               "    tell(\"dismiss\");\n"
               "});\n")
        .arg(panelPid);
}

}
