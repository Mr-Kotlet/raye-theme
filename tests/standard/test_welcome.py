"""The first-run welcome of the two sessions.

    python3 -m pytest -q tests/standard/test_welcome.py

Raye's session shows Raye's welcome (raye-first-run) and never KDE's
Welcome Center. KDE Plasma (standard) is the opposite: no Raye welcome,
KDE's own Welcome Center once, dressed in Raye's logo and links, with no
page that leads to Raye Settings.
"""
import configparser
import os
import pathlib
import re
import subprocess

TOP = pathlib.Path(__file__).resolve().parents[2]
TOOL = TOP / "session/standard/raye-desktop-profile"
BRAND = TOP / "session/standard/plasma-welcome"
INTRO = BRAND / "intro-customization.desktop"
PAGE = BRAND / "extra-pages/10-raye.qml"


def ini(path):
    cp = configparser.ConfigParser(interpolation=None, strict=False)
    cp.optionxform = str
    cp.read(path)
    return cp


def make_view(tmp_path, owners):
    xdg = tmp_path / "xdg"
    (xdg / "autostart").mkdir(parents=True)
    (xdg / "autostart/raye-first-run.desktop").write_text("[Desktop Entry]\nExec=raye-first-run\n")
    (xdg / "autostart/other.desktop").write_text("[Desktop Entry]\nExec=other\n")
    (xdg / "kded5rc").write_text((TOP / "config/kded5rc").read_text())
    bindir = tmp_path / "bin"
    bindir.mkdir()
    dq = bindir / "dpkg-query"
    dq.write_text("#!/bin/sh\n" + "".join(
        f'case " $* " in *" {pkg} "*) echo {xdg}/autostart/raye-first-run.desktop;; esac\n'
        for pkg in owners))
    dq.chmod(0o755)
    out = tmp_path / "run/raye-standard-xdg"
    out.parent.mkdir()
    env = {"PATH": f"{bindir}:{os.environ['PATH']}", "RAYE_XDG_DIR": str(xdg)}
    r = subprocess.run(["sh", str(TOOL), "mirror", str(out)], env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return out


def test_standard_session_does_not_see_the_raye_first_run_autostart(tmp_path):
    view = make_view(tmp_path, ["raye-first-run"])
    assert not (view / "autostart/raye-first-run.desktop").exists()
    assert (view / "autostart/other.desktop").exists()


def test_first_run_unit_is_skipped_by_systemd_in_the_standard_session():
    # systemd's autostart generator reads the real /etc/xdg, so the mirror
    # cannot hide the unit: the unit carries the condition
    inst = (TOP / "debian/raye-plasma-standard.install").read_text()
    line = [x for x in inst.splitlines() if x.startswith("session/standard/raye-first-run-not-in-standard.conf ")]
    assert line and line[0].endswith(r"usr/lib/systemd/user/app-raye\x2dfirst\x2drun@autostart.service.d")
    cond = ini(TOP / "session/standard/raye-first-run-not-in-standard.conf")
    assert cond["Unit"]["ConditionEnvironment"] == "!RAYE_PROFILE=standard"


def test_rayes_own_kded_never_starts_the_welcome_center():
    cp = ini(TOP / "config/kded5rc")
    # the module is kded_plasma-welcome in Plasma 6.3 and kded_plasma_welcome from 6.6 on
    assert cp["Module-kded_plasma-welcome"]["autoload"] == "false"
    assert cp["Module-kded_plasma_welcome"]["autoload"] == "false"
    assert cp["Module-donationmessage"]["autoload"] == "false"


def test_standard_view_lets_the_welcome_center_start_and_keeps_the_rest_quiet(tmp_path):
    view = make_view(tmp_path, [])
    cp = ini(view / "kded5rc")
    assert "Module-kded_plasma-welcome" not in cp
    assert "Module-kded_plasma_welcome" not in cp
    assert cp["Module-donationmessage"]["autoload"] == "false"


def test_rayes_menu_hides_the_welcome_center():
    assert '"org.kde.plasma-welcome.desktop"' in (TOP / "shell/menus/gen-menu.py").read_text()


def test_intro_is_rayes():
    d = ini(INTRO)["Desktop Entry"]
    assert "Raye" in d["Name"]
    assert d["Url"] == "https://rayelinux.com"
    assert d["Icon"].startswith("file:/usr/share/raye/")
    assert (TOP / "assets/logo" / pathlib.Path(d["Icon"]).name).is_file()
    assert d["Comment"]


def test_page_links_to_the_site_discord_and_community():
    q = PAGE.read_text()
    for url in ("https://rayelinux.com", "https://discord.gg/rayelinux", "https://community.rayelinux.com"):
        assert url in q
    assert "#7B3CFF" in q


def test_page_has_no_raye_settings_page():
    text = PAGE.read_text()
    for word in ("raye-settings", "org.raye.settings", "raye settings"):
        assert word not in text.lower()
    for m in re.finditer(r'openSystemSettings\("([^"]+)"', text):
        assert m.group(1).startswith("kcm_")


def test_branding_ships_in_the_standard_package():
    inst = (TOP / "debian/raye-plasma-standard.install").read_text()
    assert "session/standard/plasma-welcome/intro-customization.desktop usr/share/plasma/plasma-welcome" in inst
    assert "session/standard/plasma-welcome/extra-pages/10-raye.qml usr/share/plasma/plasma-welcome/extra-pages" in inst
    block = (TOP / "debian/control").read_text().split("Package: raye-plasma-standard")[1].split("\nPackage:")[0]
    assert "plasma-welcome" in block.split("Description:")[0]
