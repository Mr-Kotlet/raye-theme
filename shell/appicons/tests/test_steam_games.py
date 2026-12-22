#!/usr/bin/python3
"""raye-app-icons: a Steam game's window shows the game's own icon in the
taskbar. Steam writes an entry per game (Exec=steam steam://rungameid/<id>,
Icon=steam_icon_<id>) but no StartupWMClass, and the window is named
steam_app_<id> (Proton) or after the game's own program (cs2), so nothing
ties the two together."""

import importlib.machinery
import importlib.util
import os
import re
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
loader = importlib.machinery.SourceFileLoader(
    "raye_app_icons", os.path.join(HERE, "..", "raye-app-icons"))
spec = importlib.util.spec_from_loader("raye_app_icons", loader)
tool = importlib.util.module_from_spec(spec)
loader.exec_module(tool)

ELF = b"\x7fELF" + b"\0" * 60


def steam_entry(app="730", name="Counter-Strike 2"):
    return ("[Desktop Entry]\nName=%s\nComment=Play this game on Steam\nExec=steam steam://rungameid/%s\n"
            "Icon=steam_icon_%s\nTerminal=false\nType=Application\nCategories=Game;\n" % (name, app, app))


def matches(pattern, resource_name, resource_class):
    return re.search(pattern, resource_name + " " + resource_class) is not None


class Home:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = self.tmp.name
        self.apps = os.path.join(root, "applications")
        self.rc = os.path.join(root, "config", "kwinrulesrc")
        self.lib = os.path.join(root, "Steam", "steamapps")
        os.makedirs(self.apps)
        os.makedirs(os.path.join(root, "config"))
        os.makedirs(self.lib)

    def entry(self, name, text):
        p = os.path.join(self.apps, name)
        with open(p, "w") as f:
            f.write(text)
        return p

    def game(self, app, installdir, files):
        with open(os.path.join(self.lib, "appmanifest_%s.acf" % app), "w") as f:
            f.write('"AppState"\n{\n\t"appid"\t\t"%s"\n\t"name"\t\t"Game"\n\t"installdir"\t\t"%s"\n}\n' % (app, installdir))
        for rel, data, mode in files:
            p = os.path.join(self.lib, "common", installdir, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(data)
            os.chmod(p, mode)

    def sync(self):
        return tool.sync_web_app_rules([self.apps], self.rc, steam_libraries=[self.lib])

    def read(self):
        with open(self.rc) as f:
            return f.read()


class SteamEntry(unittest.TestCase):
    def test_game_id_of_a_steam_entry(self):
        self.assertEqual(tool.steam_game(tool.read_entry(steam_entry())), "730")

    def test_flatpak_steam_entry(self):
        keys = tool.read_entry(steam_entry().replace(
            "Exec=steam ", "Exec=flatpak run com.valvesoftware.Steam "))
        self.assertEqual(tool.steam_game(keys), "730")

    def test_not_a_steam_game(self):
        self.assertIsNone(tool.steam_game(tool.read_entry("[Desktop Entry]\nExec=steam %U\n")))
        self.assertIsNone(tool.steam_game(tool.read_entry("[Desktop Entry]\nExec=gimp\n")))


class NativePrograms(unittest.TestCase):
    def setUp(self):
        self.h = Home()
        self.addCleanup(self.h.tmp.cleanup)

    def test_the_game_program_is_found(self):
        self.h.game("730", "Counter-Strike Global Offensive", [
            ("game/bin/linuxsteamrt64/cs2", ELF, 0o755),
            ("game/bin/linuxsteamrt64/libclient.so", ELF, 0o755),
            ("game/cs2.sh", b"#!/bin/sh\n", 0o755),
            ("game/readme.txt", b"hi", 0o644),
        ])
        self.assertEqual(tool.native_programs("730", [self.h.lib]), ["cs2"])

    def test_programs_everyone_has_are_left_out(self):
        self.h.game("1", "Tool", [("bin/sh", ELF, 0o755), ("bin/python3", ELF, 0o755)])
        self.assertEqual(tool.native_programs("1", [self.h.lib]), [])

    def test_names_a_pattern_cannot_hold_are_left_out(self):
        self.h.game("2", "Odd", [("Game (x64)", ELF, 0o755), ("Game.x86_64", ELF, 0o755)])
        self.assertEqual(tool.native_programs("2", [self.h.lib]), ["Game.x86_64"])

    def test_no_manifest(self):
        self.assertEqual(tool.native_programs("999", [self.h.lib]), [])

    def test_extra_libraries_of_libraryfolders(self):
        other = os.path.join(self.h.tmp.name, "games")
        os.makedirs(os.path.join(other, "steamapps"))
        with open(os.path.join(self.h.lib, "libraryfolders.vdf"), "w") as f:
            f.write('"libraryfolders"\n{\n\t"0"\n\t{\n\t\t"path"\t\t"%s"\n\t}\n}\n' % other)
        self.assertIn(os.path.join(other, "steamapps"), tool.steam_libraries([self.h.lib]))


class Rules(unittest.TestCase):
    def setUp(self):
        self.h = Home()
        self.addCleanup(self.h.tmp.cleanup)

    def rule(self):
        text = self.h.read()
        self.assertIn("[raye-steam-Counter-Strike 2]", text)
        block = text.split("[raye-steam-Counter-Strike 2]", 1)[1].split("\n[", 1)[0]
        return dict(l.split("=", 1) for l in block.strip().splitlines())

    def test_proton_and_native_windows_get_the_game_entry(self):
        self.h.entry("Counter-Strike 2.desktop", steam_entry())
        self.h.game("730", "Counter-Strike Global Offensive", [("game/bin/linuxsteamrt64/cs2", ELF, 0o755)])
        self.assertTrue(self.h.sync())
        r = self.rule()
        self.assertEqual(r["desktopfile"], "Counter-Strike 2")
        self.assertEqual(r["desktopfilerule"], "2")
        self.assertEqual(r["wmclassmatch"], "3")
        self.assertEqual(r["wmclasscomplete"], "true")
        self.assertNotIn("\\", r["wmclass"])
        self.assertTrue(matches(r["wmclass"], "steam_app_730", "steam_app_730"))
        self.assertTrue(matches(r["wmclass"], "cs2", "cs2"))
        self.assertFalse(matches(r["wmclass"], "steam_app_7300", "steam_app_7300"))
        self.assertFalse(matches(r["wmclass"], "steam", "steam"))
        self.assertIn("raye-steam-Counter-Strike 2", self.h.read().split("rules=", 1)[1].splitlines()[0])

    def test_game_not_installed_still_matches_proton_window(self):
        self.h.entry("Counter-Strike 2.desktop", steam_entry())
        self.assertTrue(self.h.sync())
        self.assertTrue(matches(self.rule()["wmclass"], "steam_app_730", "steam_app_730"))

    def test_entry_gone_rule_gone(self):
        p = self.h.entry("Counter-Strike 2.desktop", steam_entry())
        self.h.sync()
        os.remove(p)
        self.assertTrue(self.h.sync())
        self.assertNotIn("raye-steam-", self.h.read())

    def test_second_sync_changes_nothing(self):
        self.h.entry("Counter-Strike 2.desktop", steam_entry())
        self.assertTrue(self.h.sync())
        self.assertFalse(self.h.sync())

    def test_user_rules_stay(self):
        with open(self.h.rc, "w") as f:
            f.write("[General]\ncount=1\nrules=abc\n\n[abc]\nDescription=mine\nwmclass=foo\n")
        self.h.entry("Counter-Strike 2.desktop", steam_entry())
        self.h.sync()
        text = self.h.read()
        self.assertIn("[abc]\nDescription=mine", text)
        self.assertIn("rules=abc,raye-steam-Counter-Strike 2", text)


class StartupClass(unittest.TestCase):
    """The Hyprland shell and Plasma's own task manager match StartupWMClass."""

    def setUp(self):
        self.h = Home()
        self.addCleanup(self.h.tmp.cleanup)

    def test_missing_class_is_added(self):
        p = self.h.entry("Counter-Strike 2.desktop", steam_entry())
        self.h.game("730", "Counter-Strike Global Offensive", [("game/bin/linuxsteamrt64/cs2", ELF, 0o755)])
        self.assertEqual(tool.fix_steam_classes([self.h.apps], [self.h.lib]), [p])
        with open(p) as f:
            self.assertIn("\nStartupWMClass=cs2\n", f.read())

    def test_proton_game_gets_steam_app(self):
        p = self.h.entry("Elden Ring.desktop", steam_entry("1245620", "Elden Ring"))
        self.h.game("1245620", "ELDEN RING", [("Game/eldenring.exe", b"MZ", 0o755)])
        tool.fix_steam_classes([self.h.apps], [self.h.lib])
        with open(p) as f:
            self.assertIn("\nStartupWMClass=steam_app_1245620\n", f.read())

    def test_class_already_set_is_kept(self):
        p = self.h.entry("Counter-Strike 2.desktop", steam_entry() + "StartupWMClass=mine\n")
        self.assertEqual(tool.fix_steam_classes([self.h.apps], [self.h.lib]), [])
        with open(p) as f:
            self.assertIn("StartupWMClass=mine", f.read())


if __name__ == "__main__":
    unittest.main()
