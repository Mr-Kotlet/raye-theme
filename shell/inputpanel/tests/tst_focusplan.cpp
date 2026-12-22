#include "focusplan.h"

#include <QJSEngine>
#include <QTest>

// The window the panel opens over must stay the active one on Wayland:
// apps such as Discord put the cursor back in their main text box when
// their window becomes active again, so a pick would land there instead
// of in the field the user had clicked.
class TestFocusPlan : public QObject
{
    Q_OBJECT

    // Runs the KWin script in a stand-in for KWin's scripting API and
    // returns the D-Bus calls it made, as "method arg1 arg2...".
    QStringList runScript(const QString &script, const QString &afterwards)
    {
        QJSEngine js;
        js.evaluate(QStringLiteral(
            "var calls = [];"
            "function callDBus(service, path, iface, method) {"
            "  calls.push([method].concat(Array.prototype.slice.call(arguments, 4)).join(' ')); }"
            "function makeSignal() { var s = { slots: [] };"
            "  s.connect = function (f) { s.slots.push(f); };"
            "  s.fire = function (w) { s.slots.forEach(function (f) { f(w); }); }; return s; }"
            "var discord = { resourceClass: 'discord', pid: 4000 };"
            "var files = { resourceClass: 'org.raye.files', pid: 4100 };"
            "var panelWindow = { resourceClass: 'org.raye.inputpanel', pid: 1234 };"
            "var workspace = { activeWindow: discord, cursorPos: { x: 400, y: 300 },"
            "                  windowActivated: makeSignal() };"));
        const QJSValue ran = js.evaluate(script);
        if (ran.isError())
            return {QStringLiteral("error ") + ran.toString()};
        const QJSValue after = js.evaluate(afterwards);
        if (after.isError())
            return {QStringLiteral("error ") + after.toString()};
        QStringList out;
        const QJSValue calls = js.globalObject().property(QStringLiteral("calls"));
        const int n = calls.property(QStringLiteral("length")).toInt();
        for (int i = 0; i < n; ++i)
            out << calls.property(i).toString();
        return out;
    }

private Q_SLOTS:
    void waylandOpensWithoutTheKeyboard()
    {
        QVERIFY(!FocusPlan::atOpen(true).takesKeyboard);
    }

    void x11KeepsTakingTheKeyboard()
    {
        // no layer-shell there: the panel is an ordinary window
        QVERIFY(FocusPlan::atOpen(false).takesKeyboard);
    }

    void pasteAtOnceWhenTheWindowKeptTheKeyboard()
    {
        QCOMPARE(FocusPlan::pasteDelayMs(false), 0);
    }

    void waitForTheKeyboardToComeBackAfterTyping()
    {
        QVERIFY(FocusPlan::pasteDelayMs(true) >= 100);
    }

    void scriptReportsThePointerAndTheWindow()
    {
        const QStringList calls = runScript(FocusPlan::kwinScript(1234), QString());
        QCOMPARE(calls, QStringList{QStringLiteral("placeAt 400 300 discord")});
    }

    void anotherWindowClosesThePanel()
    {
        const QStringList calls = runScript(FocusPlan::kwinScript(1234), QStringLiteral("workspace.windowActivated.fire(files)"));
        QCOMPARE(calls.value(1), QStringLiteral("dismiss"));
    }

    void theSameWindowOrThePanelItselfDoNot()
    {
        const QStringList calls = runScript(FocusPlan::kwinScript(1234),
                                            QStringLiteral("workspace.windowActivated.fire(discord);"
                                                           "workspace.windowActivated.fire(panelWindow);"
                                                           "workspace.windowActivated.fire(null)"));
        QCOMPARE(calls.size(), 1);
    }
};

QTEST_GUILESS_MAIN(TestFocusPlan)
#include "tst_focusplan.moc"
