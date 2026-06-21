"""Telegram -> PC bridge: control your own computer from your phone.

How it works:

    Phone (Telegram app)  ->  Telegram servers  ->  THIS script on your PC  ->  runs commands

Run this script on the PC you want to control (e.g. inside
``D:\\Claude_Projekte``). It long-polls Telegram for messages from *you only*
(your numeric Telegram user id) and executes a small set of safe, named
commands — open OneNote/Word, run the project's tests, git pull, etc.

Only the Python standard library is used, so there is nothing extra to install.

Setup is described in pc-remote/README.md. Quick version:
    1. Create a bot with @BotFather in Telegram -> copy the bot token.
    2. Find your numeric id (message @userinfobot) -> that is OWNER_ID.
    3. Put both into pc-remote/config.json (copy from config.example.json).
    4. Run:  python pc-remote/telegram_bridge.py
    5. Message your bot from your phone:  /help
"""

from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

API = "https://api.telegram.org/bot{token}/{method}"

CONFIG_PATH = Path(__file__).resolve().parent / "config.json"


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
def load_config() -> Dict[str, Any]:
    """Load config from config.json, with env-var overrides."""
    data: Dict[str, Any] = {}
    if CONFIG_PATH.exists():
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    # Environment variables win over the file so secrets can stay out of git.
    data["bot_token"] = os.environ.get("TELEGRAM_BOT_TOKEN", data.get("bot_token", ""))
    owner = os.environ.get("TELEGRAM_OWNER_ID", data.get("owner_id", ""))
    data["owner_id"] = str(owner)
    data.setdefault("allow_shell", False)
    data.setdefault("project_dir", str(Path(__file__).resolve().parent.parent))
    return data


# ---------------------------------------------------------------------------
# Command catalogue (safe, named actions)
# ---------------------------------------------------------------------------
# Map of app name -> launcher arguments per platform. Windows is the primary
# target; the others help when testing on a Mac/Linux box.
_WINDOWS_APPS = {
    "onenote": ["cmd", "/c", "start", "", "onenote:"],
    "word": ["cmd", "/c", "start", "", "winword"],
    "excel": ["cmd", "/c", "start", "", "excel"],
    "powerpoint": ["cmd", "/c", "start", "", "powerpnt"],
    "notepad": ["cmd", "/c", "start", "", "notepad"],
    "calc": ["cmd", "/c", "start", "", "calc"],
    "explorer": ["cmd", "/c", "start", "", "explorer"],
}


def _is_windows() -> bool:
    return platform.system().lower().startswith("win")


def list_apps() -> List[str]:
    return sorted(_WINDOWS_APPS.keys())


def parse_command(text: str) -> Tuple[str, str]:
    """Split a message into (command, argument). ``/open onenote`` -> (open, onenote)."""
    text = text.strip()
    if not text:
        return "", ""
    if text.startswith("/"):
        text = text[1:]
    parts = text.split(maxsplit=1)
    cmd = parts[0].lower()
    arg = parts[1].strip() if len(parts) > 1 else ""
    return cmd, arg


HELP_TEXT = (
    "Befehle:\n"
    "/help — diese Hilfe\n"
    "/apps — verfügbare Programme\n"
    "/open <app> — Programm öffnen (z. B. /open onenote)\n"
    "/test — Projekt-Tests laufen lassen\n"
    "/pull — git pull im Projektordner\n"
    "/status — Systeminfo\n"
    "/sh <befehl> — beliebiger Shell-Befehl (nur wenn in config aktiviert)"
)


def handle(text: str, config: Dict[str, Any]) -> str:
    """Pure command handler: returns the reply text. Executes side effects."""
    cmd, arg = parse_command(text)
    project_dir = config.get("project_dir", ".")

    if cmd in ("", "help", "start"):
        return HELP_TEXT
    if cmd == "apps":
        return "Verfügbare Programme:\n" + "\n".join(list_apps())
    if cmd == "status":
        return (
            f"OS: {platform.system()} {platform.release()}\n"
            f"Host: {platform.node()}\n"
            f"Projekt: {project_dir}"
        )
    if cmd == "open":
        return _open_app(arg)
    if cmd == "test":
        return _run(["python", "-m", "unittest", "discover", "-s", "tests"], cwd=project_dir)
    if cmd == "pull":
        return _run(["git", "pull"], cwd=project_dir)
    if cmd == "sh":
        if not config.get("allow_shell"):
            return "Shell-Befehle sind deaktiviert. In config.json \"allow_shell\": true setzen."
        if not arg:
            return "Verwendung: /sh <befehl>"
        return _run_shell(arg, cwd=project_dir)
    return f"Unbekannter Befehl: /{cmd}\n\n{HELP_TEXT}"


def _open_app(name: str) -> str:
    key = name.lower().strip()
    if key not in _WINDOWS_APPS:
        return f"Unbekanntes Programm: {name}\nVerfügbar: {', '.join(list_apps())}"
    if not _is_windows():
        return f"(Nur auf Windows) würde öffnen: {key}"
    try:
        subprocess.Popen(_WINDOWS_APPS[key])  # noqa: S603 (fixed argv)
        return f"✅ {key} geöffnet."
    except OSError as exc:
        return f"Fehler beim Öffnen von {key}: {exc}"


def _run(argv: List[str], *, cwd: str) -> str:
    try:
        result = subprocess.run(  # noqa: S603 (fixed argv)
            argv, cwd=cwd, capture_output=True, text=True, timeout=300
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"Fehler: {exc}"
    out = (result.stdout + result.stderr).strip()
    out = out[-3500:] if len(out) > 3500 else out  # keep within Telegram limits
    return f"(exit {result.returncode})\n{out or '(keine Ausgabe)'}"


def _run_shell(command: str, *, cwd: str) -> str:
    try:
        result = subprocess.run(  # noqa: S602 (explicitly opted in via config)
            command, cwd=cwd, shell=True, capture_output=True, text=True, timeout=300
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"Fehler: {exc}"
    out = (result.stdout + result.stderr).strip()
    out = out[-3500:] if len(out) > 3500 else out
    return f"(exit {result.returncode})\n{out or '(keine Ausgabe)'}"


# ---------------------------------------------------------------------------
# Telegram I/O
# ---------------------------------------------------------------------------
def _api_call(token: str, method: str, params: Dict[str, Any], timeout: int = 35) -> Any:
    url = API.format(token=token, method=method)
    data = urllib.parse.urlencode(params).encode("utf-8")
    request = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310
        return json.loads(response.read().decode("utf-8"))


def send_message(token: str, chat_id: str, text: str) -> None:
    try:
        _api_call(token, "sendMessage", {"chat_id": chat_id, "text": text}, timeout=20)
    except Exception as exc:  # noqa: BLE001 - never let a send error crash the loop
        print(f"send error: {exc}", file=sys.stderr)


def get_updates(token: str, offset: Optional[int]) -> List[Dict[str, Any]]:
    params: Dict[str, Any] = {"timeout": 30}
    if offset is not None:
        params["offset"] = offset
    payload = _api_call(token, "getUpdates", params, timeout=40)
    return payload.get("result", []) if payload.get("ok") else []


def run_bridge(config: Dict[str, Any]) -> int:
    token = config.get("bot_token", "")
    owner = str(config.get("owner_id", ""))
    if not token or not owner:
        print(
            "Fehlende Konfiguration. Setze bot_token und owner_id in "
            f"{CONFIG_PATH} (oder per Umgebungsvariablen).",
            file=sys.stderr,
        )
        return 1

    print(f"Bridge läuft. Steuere mich von deinem Handy (owner_id={owner}). Strg+C zum Beenden.")
    offset: Optional[int] = None
    while True:
        try:
            updates = get_updates(token, offset)
        except Exception as exc:  # noqa: BLE001 - network hiccups: back off, keep going
            print(f"poll error: {exc}", file=sys.stderr)
            time.sleep(5)
            continue

        for update in updates:
            offset = update["update_id"] + 1
            message = update.get("message") or update.get("edited_message")
            if not message:
                continue
            from_id = str(message.get("from", {}).get("id", ""))
            chat_id = str(message.get("chat", {}).get("id", ""))
            text = message.get("text", "")
            if from_id != owner:
                send_message(token, chat_id, "⛔ Nicht autorisiert.")
                continue
            reply = handle(text, config)
            send_message(token, chat_id, reply)


def main(argv: Optional[List[str]] = None) -> int:
    return run_bridge(load_config())


if __name__ == "__main__":
    raise SystemExit(main())
