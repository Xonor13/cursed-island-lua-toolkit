# =====================================================================
# Claude Code – lokales Setup für Windows (D:\Claude_Projekte)
# =====================================================================
# Dieses Skript installiert Claude Code LOKAL auf DEINEM PC. Nur ein
# lokal laufendes Claude Code kann Programme wie OneNote öffnen –
# eine Cloud-/Web-Session (wie diese hier) kann das nie.
#
# Ausführen (PowerShell als normaler Benutzer):
#   cd D:\Claude_Projekte
#   powershell -ExecutionPolicy Bypass -File .\windows-setup\setup.ps1
# =====================================================================

$ErrorActionPreference = "Stop"

Write-Host "== Claude Code lokales Setup ==" -ForegroundColor Cyan

function Test-Cmd($name) {
    return [bool](Get-Command $name -ErrorAction SilentlyContinue)
}

# --- 1. Node.js prüfen -------------------------------------------------
if (Test-Cmd node) {
    Write-Host "[ok] Node.js gefunden: $(node --version)"
} else {
    Write-Host "[!] Node.js fehlt." -ForegroundColor Yellow
    if (Test-Cmd winget) {
        Write-Host "    Installiere Node.js LTS via winget..."
        winget install -e --id OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements
        Write-Host "    Bitte PowerShell neu starten und Skript erneut ausfuehren." -ForegroundColor Yellow
        exit 0
    } else {
        Write-Host "    Bitte Node.js LTS manuell installieren: https://nodejs.org" -ForegroundColor Yellow
        exit 1
    }
}

# --- 2. Claude Code installieren --------------------------------------
if (Test-Cmd claude) {
    Write-Host "[ok] Claude Code bereits installiert: $(claude --version)"
} else {
    Write-Host "[*] Installiere Claude Code (npm global)..."
    npm install -g @anthropic-ai/claude-code
    Write-Host "[ok] Claude Code installiert."
}

# --- 3. Projektordner sicherstellen ----------------------------------
$projectDir = "D:\Claude_Projekte"
if (-not (Test-Path $projectDir)) {
    New-Item -ItemType Directory -Path $projectDir | Out-Null
    Write-Host "[ok] Ordner erstellt: $projectDir"
} else {
    Write-Host "[ok] Ordner vorhanden: $projectDir"
}

Write-Host ""
Write-Host "Fertig. Naechste Schritte:" -ForegroundColor Green
Write-Host "  1) cd D:\Claude_Projekte"
Write-Host "  2) claude            # Claude Code lokal starten (laeuft auf DEINEM PC)"
Write-Host "  3) Dann kann Claude lokale Befehle ausfuehren, z.B. OneNote oeffnen:"
Write-Host "       .\windows-setup\open-app.ps1 onenote"
