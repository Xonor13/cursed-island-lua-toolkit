# =====================================================================
# Telegram-Bruecke starten (auf DEINEM PC ausfuehren)
# =====================================================================
# Startet die Bridge, damit du den PC vom Handy via Telegram steuern kannst.
#
#   powershell -ExecutionPolicy Bypass -File .\pc-remote\start-bridge.ps1
# =====================================================================
$ErrorActionPreference = "Stop"

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$config = Join-Path $here "config.json"

if (-not (Test-Path $config)) {
    Write-Host "config.json fehlt." -ForegroundColor Yellow
    Write-Host "Kopiere config.example.json -> config.json und trage bot_token + owner_id ein."
    Copy-Item (Join-Path $here "config.example.json") $config
    Write-Host "Vorlage wurde nach config.json kopiert. Bitte ausfuellen und erneut starten." -ForegroundColor Yellow
    exit 1
}

Write-Host "Starte Telegram-Bruecke... (Strg+C zum Beenden)" -ForegroundColor Cyan
python (Join-Path $here "telegram_bridge.py")
