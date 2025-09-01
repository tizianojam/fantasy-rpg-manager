# Script PowerShell per catturare screenshot del debug system
param(
    [string]$OutputDir = "C:\Users\TIZIANOJAM\Desktop\Fantasy\Screenshots"
)

Write-Host "🔄 Iniziando cattura screenshot automatica..." -ForegroundColor Green

# Crea directory se non esiste
if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir -Force
    Write-Host "📁 Creata directory: $OutputDir" -ForegroundColor Yellow
}

# Carica Assembly per screenshot
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

function Capture-Screenshot {
    param(
        [string]$FilePath,
        [string]$Description
    )
    
    Write-Host "📸 Catturando: $Description" -ForegroundColor Cyan
    
    $Screen = [System.Windows.Forms.SystemInformation]::VirtualScreen
    $bitmap = New-Object System.Drawing.Bitmap $Screen.Width, $Screen.Height
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    
    $graphics.CopyFromScreen($Screen.Left, $Screen.Top, 0, 0, $bitmap.Size)
    
    $bitmap.Save($FilePath, [System.Drawing.Imaging.ImageFormat]::Png)
    
    $graphics.Dispose()
    $bitmap.Dispose()
    
    Write-Host "✅ Salvato: $FilePath" -ForegroundColor Green
}

function Wait-ForUserInput {
    param([string]$Message)
    Write-Host $Message -ForegroundColor Yellow
    Read-Host "Premi ENTER quando pronto"
}

# Timestamp per i file
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"

Write-Host "🌐 Aprendo debug system..." -ForegroundColor Blue
Start-Process "http://localhost:8000/debug"

Wait-ForUserInput "⏳ Aspetta che il debug system si carichi completamente, poi premi ENTER"

# Screenshot 1: Debug system iniziale
Capture-Screenshot -FilePath "$OutputDir\debug_system_initial_$timestamp.png" -Description "Debug System - Vista Iniziale"

Wait-ForUserInput "🔄 Clicca 'Carica e Analizza Texture', aspetta il completamento, poi premi ENTER"

# Screenshot 2: Dopo caricamento texture
Capture-Screenshot -FilePath "$OutputDir\debug_system_texture_loaded_$timestamp.png" -Description "Debug System - Texture Caricate"

Wait-ForUserInput "🎲 Clicca 'Genera Test Mappa', aspetta il completamento, poi premi ENTER"

# Screenshot 3: Dopo test mappa
Capture-Screenshot -FilePath "$OutputDir\debug_system_map_test_$timestamp.png" -Description "Debug System - Test Mappa"

Wait-ForUserInput "🔬 Clicca 'Test Tile Singoli', aspetta il completamento, poi premi ENTER"

# Screenshot 4: Dopo test tile singoli
Capture-Screenshot -FilePath "$OutputDir\debug_system_tile_test_$timestamp.png" -Description "Debug System - Test Tile Singoli"

Write-Host "🌐 Aprendo mappa principale..." -ForegroundColor Blue
Start-Process "http://localhost:8000/map"

Wait-ForUserInput "⏳ Aspetta che la mappa principale si carichi, poi premi ENTER"

# Screenshot 5: Mappa principale
Capture-Screenshot -FilePath "$OutputDir\main_map_$timestamp.png" -Description "Mappa Principale"

Write-Host "🌐 Aprendo interfaccia NPC..." -ForegroundColor Blue
Start-Process "http://localhost:8000/"

Wait-ForUserInput "⏳ Aspetta che l'interfaccia NPC si carichi, poi premi ENTER"

# Screenshot 6: Interfaccia NPC
Capture-Screenshot -FilePath "$OutputDir\npc_interface_$timestamp.png" -Description "Interfaccia NPC"

Write-Host "✅ Cattura completata! Screenshot salvati in: $OutputDir" -ForegroundColor Green

# Crea un report di riepilogo
$reportPath = "$OutputDir\screenshot_report_$timestamp.txt"
$report = @"
🔍 REPORT SCREENSHOT DEBUG SYSTEM
=================================
Timestamp: $(Get-Date)
Directory: $OutputDir

File generati:
* debug_system_initial_$timestamp.png      : Sistema debug all'avvio
* debug_system_texture_loaded_$timestamp.png : Dopo caricamento texture
* debug_system_map_test_$timestamp.png     : Dopo test generazione mappa
* debug_system_tile_test_$timestamp.png    : Dopo test tile singoli
* main_map_$timestamp.png                  : Mappa principale con texture
* npc_interface_$timestamp.png             : Interfaccia gestione NPC

PROSSIMI PASSI:
1. Analizzare gli screenshot per identificare problemi
2. Controllare se le texture vengono caricate correttamente
3. Verificare se il rendering dei tile funziona
4. Confrontare i risultati attesi con quelli ottenuti

ENDPOINT TESTATI:
- http://localhost:8000/debug   (Sistema debug)
- http://localhost:8000/map     (Mappa con texture)
- http://localhost:8000/        (Interfaccia NPC)
- http://localhost:8000/Texture/terreni.png (Texture file)
"@

$report | Out-File -FilePath $reportPath -Encoding UTF8

Write-Host "📋 Report creato: $reportPath" -ForegroundColor Blue
Write-Host "🔍 Analisi completata! Controlla i file per identificare il problema." -ForegroundColor Magenta