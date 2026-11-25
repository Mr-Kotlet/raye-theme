"""The bar's layout keys: what ships, and that both shells read them.

The numbers the Raye taskbar was built with (48 px bar, 24 px icons, the
alignment following the look) must stay the defaults, and the Hyprland panel
must take its size, its reserved space and its hiding from the same keys as
the Plasma applets, not from constants.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def rc():
    return read("shell", "lib", "rayeshellrc")


def test_shipped_defaults_are_the_old_bar():
    text = rc()
    assert re.search(r"^AlignIcons=auto$", text, re.M)
    assert re.search(r"^IconSize=24$", text, re.M)
    assert re.search(r"^BarHeight=48$", text, re.M)
    assert re.search(r"^AutoHide=false$", text, re.M)


def test_tokens_follow_the_settings():
    tokens = read("shell", "lib", "qml", "ShellTokens.qml")
    assert re.search(r"taskbarHeight:\s*ShellSettings\.barHeight", tokens)
    assert "ShellSettings.iconSize" in tokens
    # the pitch follows the button, not a constant
    assert re.search(r"buttonPitch:\s*buttonSize\s*\+", tokens)


def test_hyprland_panel_uses_the_keys():
    panel = read("hyprland", "shell", "qml", "Panel.qml")
    assert "ShellSettings.autoHide" in panel
    assert "Logic.surfaceHeight" in panel
    assert "Logic.exclusiveZone" in panel
    # the old fixed reservation is gone
    assert not re.search(r"exclusionZone:\s*height\b", panel)


# Every `panel.<name>` the panel reads must be a property of the panel window
# itself. The hide-on-its-own change moved rightWidth, groupWidth and centred
# into the inner `bar` item: `panel.rightWidth` became undefined, the task row
# got no width and the Hyprland taskbar lost every app button, and the group
# was never centred (VM 130, 2026-11-25).
WINDOW_PROPERTIES = {"width", "height", "screen", "visible", "color", "flags", "x", "y"}


def test_hyprland_panel_reads_only_its_own_properties():
    panel = read("hyprland", "shell", "qml", "Panel.qml")
    code = "\n".join(line.split("//", 1)[0] for line in panel.splitlines())
    used = set(re.findall(r"\bpanel\.([A-Za-z_]\w*)", code))
    declared = set(re.findall(r"^    (?:readonly |required )*property \S+ (\w+)", code, re.M))
    missing = sorted(used - declared - WINDOW_PROPERTIES)
    assert not missing, "Panel.qml reads panel.%s, which the panel window does not declare" % ", panel.".join(missing)
