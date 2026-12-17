# The Files sidebar icons, drawn by Qt's own SVG engine (what Files uses), must
# show up on the sidebar: light on Raye Night's dark one, dark on Raye Day's (the strongest pixel of each drawing).
# Theme 1.0.23 passed an rsvg check and still drew near-black on the dark
# sidebar of VM 180, so this one asks Qt. And KIconLoader replaces the file's
# colour-scheme style sheet with the application's palette: Files' sidebar is
# dark whatever that palette is, so every icon is drawn here a second time
# with the opposite palette text, and must keep its own ink.
#
#   python3 -m pytest art/icons/test_place_ink_qt.py   (needs qmltestrunner)

import json
import os
import re

import pytest

import test_render as r

NAMES = ["user-home", "user-desktop", "folder-download", "folder-documents", "folder-pictures",
         "folder-music", "folder-videos", "network-workgroup", "folder-remote", "folder-network"]
SIZES = ("16", "22", "24")
SURFACE = {"Raye-Dark": "#111114", "Raye": "#ffffff"}

QML = """
import QtQuick
import QtTest

Item {
    id: root
    width: 100; height: 100
    property var cases: %(cases)s

    Rectangle {
        id: bg; width: 96; height: 96
        Image { id: img; cache: false; asynchronous: false; smooth: true }
    }

    TestCase {
        name: "PlaceInk"
        when: windowShown

        function test_ink() {
            var bad = []
            for (var i = 0; i < root.cases.length; ++i) {
                var c = root.cases[i]
                img.source = ""
                img.sourceSize = Qt.size(c.px, c.px)
                img.width = c.px; img.height = c.px
                img.source = "file://" + c.file
                if (img.status !== Image.Ready) { bad.push(c.label + ": not loaded"); continue }
                bg.width = c.px; bg.height = c.px
                bg.color = c.surface
                waitForRendering(img)
                var shot = grabImage(bg)
                var n = 0, ext = c.dark ? 0 : 1
                for (var y = 0; y < c.px; ++y) for (var x = 0; x < c.px; ++x) {
                    var p = shot.pixel(x, y)
                    var d = Math.abs(p.r - bg.color.r) + Math.abs(p.g - bg.color.g) + Math.abs(p.b - bg.color.b)
                    if (d > 0.3) { ++n; var l = (p.r + p.g + p.b) / 3; ext = c.dark ? Math.max(ext, l) : Math.min(ext, l) }
                }
                if (n < 4) { bad.push(c.label + ": nothing drawn"); continue }
                // the strongest pixel of the drawing: anti-aliased thin strokes
                // are never fully ink, but a drawing in the wrong ink never gets there
                if (c.dark ? ext < 0.8 : ext > 0.25)
                    bad.push(c.label + ": strongest ink pixel " + ext.toFixed(2) + " on " + c.surface)
            }
            compare(bad.join("\\n"), "")
        }
    }
}
"""


def test_place_icons_show_on_their_sidebar(tmp_path):
    items = []
    for theme, surface in SURFACE.items():
        for size in SIZES:
            for name in NAMES:
                f = os.path.join(r.ICONS, theme, "places", size, name + ".svg")
                if os.path.exists(f):
                    items.append({"file": f, "px": int(size), "surface": surface, "dark": theme == "Raye-Dark",
                                  "label": f"{theme}/{size}/{name}"})
    assert len(items) > 20
    hostile = {"Raye-Dark": "#232629", "Raye": "#fcfcfc"}      # palette text against the surface
    sheet = re.compile(r'(<style[^>]*id="current-color-scheme"[^>]*>).*?(</style>)', re.S)
    for i, it in enumerate(list(items)):
        text = open(it["file"], encoding="utf-8").read()
        theme = it["label"].split("/")[0]
        fake = f".ColorScheme-Text{{color:{hostile[theme]}}}"
        # a root color too: the palette sets the text colour of the whole icon
        text = sheet.sub(lambda m: m.group(1) + fake + m.group(2), text)
        text = re.sub(r'(<svg\b[^>]*?) color="#[0-9A-Fa-f]{6}"', r'\1', text, count=1)
        text = text.replace("<svg ", f'<svg color="{hostile[theme]}" ', 1)
        out = tmp_path / f"palette-{i}.svg"
        out.write_text(text, encoding="utf-8")
        items.append({**it, "file": str(out), "label": it["label"] + " (palette text " + hostile[theme] + ")"})
    runner = r.find_runner()
    if not runner or not r.svg_plugin():
        if os.environ.get("DEB_BUILD_MAINT_OPTIONS"):
            pytest.fail("qmltestrunner or Qt's SVG plugin not found in the package build")
        pytest.skip("needs qmltestrunner and Qt's SVG image plugin")
    qml = tmp_path / "tst_place_ink.qml"
    qml.write_text(QML % {"cases": json.dumps(items)})
    import subprocess
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    p = subprocess.run([runner, "-input", str(qml)], capture_output=True, text=True, env=env, timeout=600)
    out = p.stdout + p.stderr
    assert p.returncode == 0 and "PASS   : qmltestrunner::PlaceInk::test_ink()" in out, out
