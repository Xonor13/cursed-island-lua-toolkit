# =====================================================================
# Lokaler App-Starter für Windows
# =====================================================================
# Öffnet Programme auf DEINEM PC. Funktioniert nur lokal ausgeführt,
# NICHT aus einer Cloud-/Web-Session heraus.
#
# Verwendung:
#   .\windows-setup\open-app.ps1 onenote
#   .\windows-setup\open-app.ps1 word
#   .\windows-setup\open-app.ps1 excel
#   .\windows-setup\open-app.ps1 notepad
# =====================================================================

param(
    [Parameter(Mandatory = $true)]
    [string]$App
)

switch ($App.ToLower()) {
    "onenote" {
        # Versucht zuerst die Desktop/Store-App per URI, dann den Klassiker.
        try {
            Start-Process "onenote:" -ErrorAction Stop
        } catch {
            Start-Process "ONENOTE.EXE"
        }
        Write-Host "OneNote geoeffnet."
    }
    "word"    { Start-Process "winword"; Write-Host "Word geoeffnet." }
    "excel"   { Start-Process "excel";   Write-Host "Excel geoeffnet." }
    "powerpoint" { Start-Process "powerpnt"; Write-Host "PowerPoint geoeffnet." }
    "notepad" { Start-Process "notepad"; Write-Host "Notepad geoeffnet." }
    "explorer" { Start-Process "explorer" "D:\Claude_Projekte"; Write-Host "Explorer geoeffnet." }
    default {
        Write-Host "Unbekannte App: $App" -ForegroundColor Yellow
        Write-Host "Versuche generischen Start..."
        Start-Process $App
    }
}
