# 📱➡️🖥️ PC vom Handy steuern – mit Claude Code (Telegram-Brücke)

Steuere deinen Windows-PC **von deinem Handy aus mit echtem Claude Code**.
Du tippst freien Text in Telegram → die Brücke gibt ihn an das **lokal auf
deinem PC laufende Claude Code** weiter → Claude macht es (OneNote öffnen,
Code ändern, Befehle ausführen … *alles*).

```
Handy (Telegram)  →  Telegram-Server  →  telegram_bridge.py auf deinem PC  →  claude -p "..."  →  steuert den PC
```

Das ist der **einzige** Weg „alles per Handy mit Claude steuern": Die Claude-
Handy-App selbst läuft in der Cloud und kann deinen PC nicht erreichen –
deshalb läuft Claude Code **lokal** auf dem PC und das Handy redet per
Telegram mit ihm.

Nur **deine** Telegram-ID darf den Bot steuern. Die Brücke selbst nutzt nur die
Python-Standardbibliothek – keine Extra-Pakete nötig.

## Voraussetzung: Claude Code lokal
Damit freier Text funktioniert, muss **Claude Code auf dem PC installiert und
angemeldet** sein:
```powershell
npm install -g @anthropic-ai/claude-code   # einmalig (siehe ../windows-setup)
claude login                                # einmalig anmelden
```
(Alternativ Umgebungsvariable `ANTHROPIC_API_KEY` setzen.)

---

## Einrichtung (einmalig, ~5 Minuten)

### 1. Bot erstellen
- In Telegram **@BotFather** öffnen → `/newbot` → Namen vergeben.
- Du bekommst einen **Token** wie `123456:ABC-DEF...`. Kopieren.

### 2. Deine Telegram-ID herausfinden
- In Telegram **@userinfobot** anschreiben → er nennt dir deine **numerische Id**
  (z. B. `987654321`).

### 3. Konfiguration anlegen
- `config.example.json` nach `config.json` kopieren und ausfüllen:

```json
{
  "bot_token": "123456:ABC-DEF...",
  "owner_id": "987654321",
  "allow_shell": false,
  "project_dir": "D:\\Claude_Projekte\\🌟 PC app controls"
}
```

> Tipp: Statt in der Datei kannst du Token/ID auch als Umgebungsvariablen
> `TELEGRAM_BOT_TOKEN` und `TELEGRAM_OWNER_ID` setzen (bleibt aus git heraus).

### 4. Brücke starten (auf dem PC)
```powershell
cd "D:\Claude_Projekte\🌟 PC app controls"
powershell -ExecutionPolicy Bypass -File .\pc-remote\start-bridge.ps1
```

### 5. Vom Handy steuern
Schreib deinem Bot in Telegram **einfach, was er tun soll** (freier Text →
geht direkt an Claude Code):
```
öffne OneNote
leg in OneNote eine Notiz "Einkauf" an
ändere in README.md die Überschrift und committe
welche Dateien liegen im Projekt?
```
Oder Schnellbefehle:
```
/help
/open onenote
/test
/new        (neue Unterhaltung)
```

---

## Befehle

| Eingabe | Wirkung |
|---|---|
| *freier Text* | Geht direkt an Claude Code auf dem PC (macht alles) |
| `/claude <text>` | Dasselbe, explizit |
| `/new` | Neue Claude-Unterhaltung starten |
| `/help` | Hilfe anzeigen |
| `/apps` | Liste der schnell öffenbaren Programme |
| `/open <app>` | Programm direkt öffnen (`onenote`, `word`, `excel`, `powerpoint`, `notepad`, `calc`, `explorer`) |
| `/test` | Projekt-Tests (`unittest`) laufen lassen |
| `/pull` | `git pull` im Projektordner |
| `/status` | Systeminfo |
| `/sh <befehl>` | Beliebiger Shell-Befehl – **nur** wenn `"allow_shell": true` |

### Wie autonom soll Claude sein?
In `config.json` unter `claude.permission_mode`:
- `acceptEdits` (Standard) – ändert Dateien selbstständig, aber sicher.
- `bypassPermissions` – **keinerlei** Rückfragen, Claude darf alles sofort.
  Mächtig, aber riskant (kein Schutz vor Fehlern/Prompt-Injection). Nur nutzen,
  wenn dir das bewusst ist.

---

## Immer laufen lassen ("autonom")

Damit der Bot dauerhaft erreichbar ist, muss `telegram_bridge.py` laufen.
Einfachste Variante: Verknüpfung von `start-bridge.ps1` in den Autostart legen
(`Win`+`R` → `shell:startup` → Verknüpfung hineinziehen). Dann startet die
Brücke bei jedem Hochfahren mit.

---

## Sicherheit

- Es reagiert **nur** auf deine `owner_id`; alle anderen bekommen „Nicht autorisiert".
- `/sh` (beliebige Befehle) ist standardmäßig **aus**. Aktiviere es nur, wenn du
  weißt, was du tust – ein laufender Bot mit `allow_shell` kann alles auf dem PC.
- Der Bot-Token ist wie ein Passwort: nicht weitergeben, nicht ins git committen
  (`config.json` ist per `.gitignore` ausgeschlossen).
