"""Each session starts only its own parts.

    python3 -m pytest -q tests/standard/test_session_parts.py

Both sessions run as XDG_CURRENT_DESKTOP=KDE; the standard one exports
RAYE_PROFILE=standard and Raye's exports raye. systemd makes the autostart
units from the real /etc/xdg, so each unit tells the sessions apart with a
condition in a drop-in.
"""
import configparser
import pathlib

TOP = pathlib.Path(__file__).resolve().parents[2]
INSTALL = (TOP / "debian/raye-plasma-standard.install").read_text()
UNITS = "usr/lib/systemd/user/"

# parts of Raye's desktop: they never start in KDE Plasma (standard)
RAYE_ONLY = [
    r"app-raye\x2dfirst\x2drun@autostart.service.d",
    r"app-raye\x2dtray\x2ddefaults@autostart.service.d",
    r"app-org.raye.settings.windows\x2dimport@autostart.service.d",
]
# parts of KDE Plasma (standard): they never start in Raye's session
STANDARD_ONLY = [
    r"app-raye\x2dstandard\x2ddefaults@autostart.service.d",
]


def condition(source):
    cp = configparser.ConfigParser(interpolation=None, strict=False)
    cp.optionxform = str
    cp.read(TOP / "session/standard" / source)
    return cp["Unit"]["ConditionEnvironment"]


def dropins(source):
    return {line.split()[1] for line in INSTALL.splitlines() if line.startswith(f"session/standard/{source} ")}


def test_raye_only_units_are_skipped_in_the_standard_session():
    assert condition("raye-only-not-in-standard.conf") == "!RAYE_PROFILE=standard"
    assert dropins("raye-only-not-in-standard.conf") >= {UNITS + u for u in RAYE_ONLY}


def test_standard_only_units_are_skipped_in_rayes_session():
    assert condition("standard-only-not-in-raye.conf") == "RAYE_PROFILE=standard"
    assert dropins("standard-only-not-in-raye.conf") >= {UNITS + u for u in STANDARD_ONLY}


def test_the_unit_names_match_the_autostart_files_they_guard():
    # systemd escapes "-" in a name as \x2d and keeps the dots
    guarded = {
        r"raye\x2dtray\x2ddefaults": TOP / "session/raye-tray-defaults.desktop",
        r"raye\x2dstandard\x2ddefaults": TOP / "session/standard/raye-standard-defaults.desktop",
    }
    for unit, desktop in guarded.items():
        assert desktop.exists()
        assert desktop.name.replace("-", r"\x2d").removesuffix(".desktop") == unit
