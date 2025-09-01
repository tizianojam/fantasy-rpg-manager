# Script per testare la mappa responsiva
param(
    [string]$TestDir = "C:\Users\TIZIANOJAM\Desktop\Fantasy\ResponsiveTests"
)

Write-Host "🧪 Test Mappa Responsiva - Sistema Fantasy Map" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green

# Crea directory test se non esiste
if (-not (Test-Path $TestDir)) {
    New-Item -ItemType Directory -Path $TestDir -Force
    Write-Host "📁 Creata directory test: $TestDir" -ForegroundColor Yellow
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

Write-Host "🌐 Aprendo mappa responsiva..." -ForegroundColor Blue
Start-Process "http://localhost:8000/map"

Wait-ForUserInput "⏳ Aspetta che la mappa si carichi completamente, poi premi ENTER"

Write-Host "🔍 FASE 1: Test dimensioni finestra normali" -ForegroundColor Magenta
Capture-Screenshot -FilePath "$TestDir\responsive_normal_$timestamp.png" -Description "Mappa - Finestra Normale"

Wait-ForUserInput "📏 RIDUCI la finestra del browser alla METÀ della larghezza, poi premi ENTER"
Capture-Screenshot -FilePath "$TestDir\responsive_narrow_$timestamp.png" -Description "Mappa - Finestra Stretta"

Wait-ForUserInput "📏 ALLARGA la finestra del browser al MASSIMO, poi premi ENTER"  
Capture-Screenshot -FilePath "$TestDir\responsive_wide_$timestamp.png" -Description "Mappa - Finestra Larga"

Wait-ForUserInput "📏 RIDUCI l'ALTEZZA della finestra alla METÀ, poi premi ENTER"
Capture-Screenshot -FilePath "$TestDir\responsive_short_$timestamp.png" -Description "Mappa - Finestra Bassa"

Wait-ForUserInput "📏 Riporta la finestra a dimensioni NORMALI, poi premi ENTER"

Write-Host "🔍 FASE 2: Test interazioni mouse" -ForegroundColor Magenta
Wait-ForUserInput "🖱️ SPOSTA il mouse su vari punti della mappa. Verifica che i tooltip appaiano correttamente. Premi ENTER quando fatto"

Wait-ForUserInput "🖱️ CLICCA su una location (punto colorato). Verifica che il popup appaia. Premi ENTER quando fatto"
Capture-Screenshot -FilePath "$TestDir\responsive_popup_$timestamp.png" -Description "Mappa - Popup Location"

Wait-ForUserInput "🖱️ TRASCINA la mappa per fare PAN. Verifica che il movimento funzioni. Premi ENTER quando fatto"

Write-Host "🔍 FASE 3: Test zoom responsive" -ForegroundColor Magenta  
Wait-ForUserInput "🔍 USA la rotella del mouse per fare ZOOM IN. Verifica la qualità delle texture. Premi ENTER quando fatto"
Capture-Screenshot -FilePath "$TestDir\responsive_zoom_in_$timestamp.png" -Description "Mappa - Zoom In"

Wait-ForUserInput "🔍 USA la rotella del mouse per fare ZOOM OUT. Premi ENTER quando fatto"
Capture-Screenshot -FilePath "$TestDir\responsive_zoom_out_$timestamp.png" -Description "Mappa - Zoom Out"

Write-Host "🔍 FASE 4: Test resize dinamico" -ForegroundColor Magenta
Wait-ForUserInput "↔️ RIDIMENSIONA la finestra del browser trascinando i bordi. Verifica che la mappa si adatti. Premi ENTER quando fatto"
Capture-Screenshot -FilePath "$TestDir\responsive_dynamic_resize_$timestamp.png" -Description "Mappa - Resize Dinamico"

# Crea report dettagliato
$reportPath = "$TestDir\responsive_test_report_$timestamp.txt"
$report = @'
🧪 REPORT TEST MAPPA RESPONSIVA
===============================
Timestamp: ' + (Get-Date) + '
Directory: ' + $TestDir + '

SCREENSHOT CATTURATI:
* responsive_normal_' + $timestamp + '.png      : Finestra browser normale
* responsive_narrow_' + $timestamp + '.png      : Finestra browser stretta (meta larghezza)
* responsive_wide_' + $timestamp + '.png        : Finestra browser larga (massima)
* responsive_short_' + $timestamp + '.png       : Finestra browser bassa (meta altezza)
* responsive_popup_' + $timestamp + '.png       : Popup location attivo
* responsive_zoom_in_' + $timestamp + '.png     : Zoom ingrandito
* responsive_zoom_out_' + $timestamp + '.png    : Zoom ridotto
* responsive_dynamic_resize_' + $timestamp + '.png : Dopo resize dinamico

CHECKLIST VERIFICA MANUALE:
- La mappa si ridimensiona quando cambia la finestra browser
- I tooltip mouse appaiono nelle posizioni corrette
- I click sulle location funzionano correttamente
- Il pan (trascinamento) della mappa funziona
- Lo zoom mantiene la qualita delle texture
- Non ci sono linee bianche tra i tile
- Le coordinate mouse sono accurate a tutti i livelli di zoom
- Le location (punti colorati) sono visibili e cliccabili
- I popup delle location si aprono correttamente
- Il resize dinamico della finestra aggiorna la mappa

PROBLEMI RILEVATI:
- Compilare manualmente dopo i test

CONFIGURAZIONE VERIFICATA:
- Dimensioni responsive: calc(100vw - 40px) x calc(100vh - 120px)
- Pixel Size: 32px per tile
- Tile Size: 170px dalla texture 1024x1024
- Map Size: 120 x 90 tile
- Image Smoothing: Disabilitato per pixel-art
- Mouse Coordinate Scaling: Implementato

ENDPOINTS TESTATI:
- http://localhost:8000/map           (Mappa responsive)
- http://localhost:8000/api/locations (API location)
- http://localhost:8000/Texture/terreni.png (Texture tileset)

PROSSIMI PASSI SE CI SONO PROBLEMI:
1. Verificare calcoli responsive in calculateResponsiveDimensions()
2. Controllare coordinate mouse in getMouseCoords()
3. Verificare listener resize window
4. Testare su diversi browser
5. Verificare performance con map grandi
'@

$report | Out-File -FilePath $reportPath -Encoding UTF8

Write-Host "📋 Report creato: $reportPath" -ForegroundColor Blue
Write-Host "✅ Test responsivo completato!" -ForegroundColor Green
Write-Host "🔍 Controlla gli screenshot e compila il report per identificare eventuali problemi." -ForegroundColor Cyan

Write-Host "`n🌐 Endpoint disponibili:" -ForegroundColor Yellow
Write-Host "   - Mappa: http://localhost:8000/map" -ForegroundColor White
Write-Host "   - Debug: http://localhost:8000/debug" -ForegroundColor White
Write-Host "   - NPC:   http://localhost:8000/" -ForegroundColor White

Read-Host "Premi ENTER per terminare"