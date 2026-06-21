# 📱➡️🖥️ PC vom Handy steuern (Telegram-Brücke)

Steuere deinen Windows-PC **von deinem Handy aus** – OneNote öffnen, Projekt-Tests
laufen lassen usw. Funktioniert über **Telegram**, weil die Claude-Handy-App
selbst nur in der Cloud läuft und deinen PC technisch nicht erreichen kann.

```
Handy (Telegram)  →  Telegram-Server  →  telegram_bridge.py auf deinem PC  →  führt Befehle aus
```

Nur **deine** Telegram-ID darf den Bot steuern. Es wird nur die Python-
Standardbibliothek benutzt – keine Extra-Pakete nötig.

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
Schreib deinem Bot in Telegram:
```
/help
/open onenote
/test
/status
```

---

## Befehle

| Befehl | Wirkung |
|---|---|
| `/help` | Hilfe anzeigen |
| `/apps` | Liste der öffenbaren Programme |
| `/open <app>` | Programm öffnen (`onenote`, `word`, `excel`, `powerpoint`, `notepad`, `calc`, `explorer`) |
| `/test` | Projekt-Tests (`unittest`) laufen lassen |
| `/pull` | `git pull` im Projektordner |
| `/status` | Systeminfo |
| `/sh <befehl>` | Beliebiger Shell-Befehl – **nur** wenn `"allow_shell": true` |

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
