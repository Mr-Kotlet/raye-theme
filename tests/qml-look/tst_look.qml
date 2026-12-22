// org.raye.ui follows rayeshellrc [Appearance] Look through its plugin:
// run with XDG_CONFIG_HOME=tests/qml-look/config (Look=10).
import QtQuick
import QtTest
import org.raye.ui

TestCase {
    name: "RayeUiLook"

    function test_the_look_comes_from_rayeshellrc() {
        verify(Tokens.lookFollowsShell, "plugin not loaded")
        compare(Tokens.look, "windows10")
        verify(Tokens.windows10)
        compare(Tokens.radiusOverlay, 0)
    }
}
