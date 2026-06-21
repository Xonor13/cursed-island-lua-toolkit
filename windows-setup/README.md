# Windows-Setup: Claude Code lokal (für `D:\Claude_Projekte`)

> **Wichtig:** Programme wie **OneNote** auf deinem PC öffnen kann **nur ein
> lokal auf deinem Windows-Rechner laufendes Claude Code** – nicht die
> Cloud-/Web-Session. Dieses Paket richtet genau das lokale Setup ein.

## Warum?

- **Claude Code on the web** (z. B. über Handy/Browser) läuft in einem
  isolierten **Cloud-Linux-Container** von Anthropic. Der hat keinen Zugriff
  auf dein Laufwerk `D:`, deinen Bildschirm oder installierte Programme.
- **Claude Code lokal** (CLI/Desktop-App) läuft **auf deinem PC** und darf
  daher lokale Befehle ausführen – inklusive „OneNote öffnen".

## Einrichtung (einmalig)

1. Dieses Repo lokal nach `D:\Claude_Projekte` holen (oder Ordner dorthin kopieren).
2. PowerShell öffnen und ausführen:

   ```powershell
   cd D:\Claude_Projekte
   powershell -ExecutionPolicy Bypass -File .\windows-setup\setup.ps1
   ```

   Das Skript installiert (falls nötig) **Node.js** und **Claude Code**
   und legt den Projektordner an.

## Claude Code lokal starten

```powershell
cd D:\Claude_Projekte
claude
```

Jetzt läuft Claude **auf deinem PC**. In dieser lokalen Session kann Claude
Programme starten, z. B.:

```powershell
.\windows-setup\open-app.ps1 onenote   # OneNote
.\windows-setup\open-app.ps1 word      # Word
.\windows-setup\open-app.ps1 explorer  # Datei-Explorer im Projektordner
```

## Hinweis zu „voller Zugriff"

Ob die lokale Claude-Session Befehle ohne Rückfrage ausführt, steuerst du über
die lokalen Berechtigungen (`/permissions` in der Session bzw.
`~/.claude/settings.json`). Erteile Rechte bewusst – ein lokal laufender Agent
hat echten Zugriff auf deinen Rechner.
