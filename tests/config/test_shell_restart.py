# SPDX-License-Identifier: GPL-3.0-or-later
"""The desktop comes back after plasmashell crashes, however often.

Plasma's own unit restarts plasmashell on failure, but systemd gives up
after the third restart within a minute ("Start request repeated too
quickly"): a shell that crashes again at each change of screens (a screen
plugged in, then the screens settling) then stays down, and the taskbar,
Start and the desktop are gone until the next sign-in. Raye's drop-in
never gives up and waits a little longer each time, up to half a minute.
"""
import configparser
import re
import unittest
from pathlib import Path

TOP = Path(__file__).resolve().parents[2]
INSTALL = (TOP / "debian/raye-theme.install").read_text()
DROPIN = TOP / "config/systemd/user/plasma-plasmashell.service.d/raye-restart.conf"


def read(path):
    cfg = configparser.ConfigParser(strict=False, interpolation=None)
    cfg.optionxform = str
    cfg.read(path)
    return cfg


def seconds(value):
    m = re.fullmatch(r"(\d+(?:\.\d+)?)(ms|s|min)?", value.strip())
    if not m:
        raise ValueError(value)
    n = float(m.group(1))
    return {"ms": n / 1000, "min": n * 60}.get(m.group(2), n)


class ShellRestart(unittest.TestCase):
    def setUp(self):
        self.assertTrue(DROPIN.is_file(), "no drop-in for plasma-plasmashell.service")
        self.cfg = read(DROPIN)

    def test_installed_next_to_plasmas_unit(self):
        self.assertIn("config/systemd/user/plasma-plasmashell.service.d usr/lib/systemd/user", INSTALL)

    def test_never_gives_up(self):
        self.assertEqual(seconds(self.cfg["Unit"]["StartLimitIntervalSec"]), 0)

    def test_restarts_after_a_crash(self):
        self.assertIn(self.cfg["Service"]["Restart"], ("on-failure", "on-abnormal", "always"))

    def test_first_restart_is_quick_then_slower(self):
        svc = self.cfg["Service"]
        self.assertLessEqual(seconds(svc["RestartSec"]), 2)
        self.assertGreaterEqual(int(svc["RestartSteps"]), 3)
        self.assertLessEqual(seconds(svc["RestartMaxDelaySec"]), 30)
        self.assertGreater(seconds(svc["RestartMaxDelaySec"]), seconds(svc["RestartSec"]))


if __name__ == "__main__":
    unittest.main()
