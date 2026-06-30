"""Smoke tests for the UI-free control center logic."""

import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Use a throwaway config file so tests never touch the real one.
_TMP_CONFIG = Path(__file__).resolve().parent / "_tmp_config.json"
os.environ["CURSED_ISLAND_CONFIG"] = str(_TMP_CONFIG)

from pcapp import config as config_module  # noqa: E402
from pcapp import i18n  # noqa: E402
from pcapp.cli import main as cli_main  # noqa: E402
from pcapp.repo_manager import RepoManager, RepoManagerError  # noqa: E402
from pcapp.toolkit import Toolkit  # noqa: E402


class ConfigTests(unittest.TestCase):
    def tearDown(self):
        if _TMP_CONFIG.exists():
            _TMP_CONFIG.unlink()

    def test_defaults_when_missing(self):
        cfg = config_module.load()
        self.assertEqual(cfg["language"], "en")
        self.assertIn("modules", cfg)

    def test_round_trip(self):
        cfg = config_module.load()
        cfg["language"] = "de"
        config_module.save(cfg)
        self.assertEqual(config_module.load()["language"], "de")

    def test_corrupt_file_falls_back(self):
        _TMP_CONFIG.write_text("{not json", encoding="utf-8")
        self.assertEqual(config_module.load()["language"], "en")


class ToolkitTests(unittest.TestCase):
    def tearDown(self):
        if _TMP_CONFIG.exists():
            _TMP_CONFIG.unlink()

    def test_toggle_and_persist(self):
        tk = Toolkit()
        first = tk.list_modules()[0].key
        self.assertFalse(tk.is_enabled(first))
        self.assertTrue(tk.toggle(first))
        tk.save()
        self.assertTrue(Toolkit().is_enabled(first))

    def test_enable_disable_all(self):
        tk = Toolkit()
        tk.enable_all()
        self.assertTrue(all(m.enabled for m in tk.list_modules()))
        tk.disable_all()
        self.assertTrue(all(not m.enabled for m in tk.list_modules()))

    def test_unknown_module_raises(self):
        with self.assertRaises(KeyError):
            Toolkit().set_enabled("does_not_exist", True)


class I18nTests(unittest.TestCase):
    def test_translation_and_fallback(self):
        self.assertEqual(i18n.t("save", "de"), "Speichern")
        # Unknown language falls back to English.
        self.assertEqual(i18n.t("save", "xx"), "Save")
        # Unknown key returns the key itself.
        self.assertEqual(i18n.t("nope", "en"), "nope")


class RepoManagerTests(unittest.TestCase):
    def test_requires_token(self):
        # Ensure no ambient token leaks in from the environment.
        saved = os.environ.pop("GITHUB_TOKEN", None)
        try:
            manager = RepoManager(token="")
            self.assertFalse(manager.authenticated)
            with self.assertRaises(RepoManagerError):
                manager.list_repos()
        finally:
            if saved is not None:
                os.environ["GITHUB_TOKEN"] = saved

    def test_create_validates_name(self):
        manager = RepoManager(token="fake")
        with self.assertRaises(RepoManagerError):
            manager.create_repo("")


class CliTests(unittest.TestCase):
    def tearDown(self):
        if _TMP_CONFIG.exists():
            _TMP_CONFIG.unlink()

    def test_modules_command(self):
        self.assertEqual(cli_main(["modules", "--enable-all"]), 0)
        self.assertEqual(cli_main(["modules", "--disable-all"]), 0)

    def test_config_command(self):
        self.assertEqual(cli_main(["config", "--set-language", "fr"]), 0)
        self.assertEqual(config_module.load()["language"], "fr")


if __name__ == "__main__":
    unittest.main()
