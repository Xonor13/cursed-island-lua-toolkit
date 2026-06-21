"""Tests for the Telegram bridge command logic (no network, no subprocess)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pc-remote"))

import telegram_bridge as bridge  # noqa: E402


class ParseTests(unittest.TestCase):
    def test_strips_slash_and_splits(self):
        self.assertEqual(bridge.parse_command("/open onenote"), ("open", "onenote"))

    def test_no_arg(self):
        self.assertEqual(bridge.parse_command("/help"), ("help", ""))

    def test_empty(self):
        self.assertEqual(bridge.parse_command("   "), ("", ""))

    def test_without_slash(self):
        self.assertEqual(bridge.parse_command("status"), ("status", ""))


class HandleTests(unittest.TestCase):
    def setUp(self):
        # Claude forwarding disabled so free-text tests don't shell out.
        self.config = {
            "allow_shell": False,
            "project_dir": ".",
            "claude": {"enabled": False},
        }

    def test_help(self):
        self.assertIn("/open", bridge.handle("/help", self.config))

    def test_free_text_goes_to_claude(self):
        # With forwarding disabled we get the disabled hint, proving routing.
        self.assertIn("deaktiviert", bridge.handle("öffne OneNote bitte", self.config))

    def test_new_resets_session(self):
        bridge._runtime["claude_started"] = True
        self.assertIn("Neue", bridge.handle("/new", self.config))
        self.assertFalse(bridge._runtime["claude_started"])

    def test_apps_lists_onenote(self):
        self.assertIn("onenote", bridge.handle("/apps", self.config))

    def test_unknown(self):
        self.assertIn("Unbekannter Befehl", bridge.handle("/frobnicate", self.config))

    def test_open_unknown_app(self):
        self.assertIn("Unbekanntes Programm", bridge.handle("/open spotify", self.config))

    def test_shell_disabled_by_default(self):
        self.assertIn("deaktiviert", bridge.handle("/sh echo hi", self.config))

    def test_status_reports_os(self):
        self.assertIn("OS:", bridge.handle("/status", self.config))


if __name__ == "__main__":
    unittest.main()
