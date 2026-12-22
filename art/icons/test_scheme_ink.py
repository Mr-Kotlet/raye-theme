# An icon drawn in currentColor takes its colour from the colour scheme's
# style sheet. A renderer that does not resolve that sheet (it came out as
# near-black strokes on Files' dark sidebar) falls back to the inherited
# `color`, which must therefore be the theme's own ink for that variant.
#
#   python3 -m pytest art/icons/test_scheme_ink.py

import os
import re
import shutil
import subprocess
import tempfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "icons")
SHEET = re.compile(r'<style[^>]*id="current-color-scheme"[^>]*>(.*?)</style>', re.S)
TEXT = re.compile(r"\.ColorScheme-Text\{color:(#[0-9A-Fa-f]{6})\}")
ROOT = re.compile(r"<svg\b[^>]*>")
SAMPLES = [("Raye-Dark", "places/16/user-home.svg"), ("Raye-Dark", "places/16/user-desktop.svg"),
           ("Raye-Dark", "devices/16/computer.svg"), ("Raye", "places/16/user-home.svg")]


def scheme_files():
    for theme in ("Raye", "Raye-Dark"):
        for base, _, names in os.walk(os.path.join(ICONS, theme)):
            for n in names:
                if n.endswith(".svg"):
                    yield os.path.join(base, n)


def test_every_scheme_icon_carries_its_ink_as_the_inherited_colour():
    bad = []
    for path in scheme_files():
        text = open(path, encoding="utf-8").read()
        sheet = SHEET.search(text)
        if not sheet:
            continue
        ink = TEXT.search(sheet.group(1)).group(1).lower()
        root = ROOT.search(text).group(0)
        m = re.search(r'\scolor="(#[0-9A-Fa-f]{6})"', root)
        if not m or m.group(1).lower() != ink:
            bad.append(os.path.relpath(path, ICONS))
    assert not bad, f"{len(bad)} icons without their ink as color, e.g. {bad[:3]}"


@pytest.mark.skipif(shutil.which("rsvg-convert") is None, reason="needs rsvg-convert")
@pytest.mark.parametrize("theme,rel", SAMPLES)
def test_icon_is_visible_on_its_surface_without_the_style_sheet(theme, rel):
    text = open(os.path.join(ICONS, theme, rel), encoding="utf-8").read()
    text = SHEET.sub("", text)
    dark = theme == "Raye-Dark"
    with tempfile.TemporaryDirectory() as d:
        svg, png = os.path.join(d, "i.svg"), os.path.join(d, "i.png")
        open(svg, "w", encoding="utf-8").write(text)
        subprocess.run(["rsvg-convert", "-w", "64", "-h", "64", "-b", "#111114" if dark else "#ffffff",
                        svg, "-o", png], check=True)
        out = subprocess.run(["convert", png, "-colorspace", "Gray", "-format", "%[fx:minima] %[fx:maxima]", "info:"],
                             capture_output=True, text=True, check=True).stdout.split()
    lo, hi = float(out[0]), float(out[1])
    # something must differ from the surface by a clear margin
    assert (hi > 0.6) if dark else (lo < 0.4), f"{theme}/{rel} is lost on its surface: {out}"


def test_place_icons_write_their_ink_instead_of_currentColor():
    # Files draws icons through QtSvg, which left stroke:currentColor near-black on
    # its dark sidebar even with the style sheet and a root color (VM 180, theme 1.0.23)
    bad = []
    for theme in ("Raye", "Raye-Dark"):
        top = os.path.join(ICONS, theme, "places")
        for base, _, names in os.walk(top):
            for n in names:
                p = os.path.join(base, n)
                if n.endswith(".svg") and not os.path.islink(p) and "currentColor" in open(p, encoding="utf-8").read():
                    bad.append(os.path.relpath(p, ICONS))
    assert not bad, f"{len(bad)} place icons still use currentColor, e.g. {bad[:3]}"
