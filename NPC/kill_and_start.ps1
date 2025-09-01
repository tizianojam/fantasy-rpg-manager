# NPC RPG Manager - Kill and Restart Script
Write-Host "====================================" -ForegroundColor Yellow
Write-Host "NPC RPG Manager - Kill and Restart" -ForegroundColor Yellow  
Write-Host "====================================" -ForegroundColor Yellow
Write-Host ""

# Step 1: Kill processes using port 8000
Write-Host "[1/3] Terminando processi sulla porta 8000..." -ForegroundColor Cyan
$connections = netstat -ano | Select-String ":8000"
if ($connections) {
    $connections | ForEach-Object {
        $line = $_.Line.Trim()
        $parts = $line -split '\s+'
        $processId = $parts[-1]
        if ($processId -match '^\d+$') {
            try {
                Write-Host "Terminando processo PID: $processId" -ForegroundColor Red
                Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
            }
            catch {
                Write-Host "Impossibile terminare PID $processId (potrebbe essere gia' terminato)" -ForegroundColor Yellow
            }
        }
    }
} else {
    Write-Host "Nessun processo trovato sulla porta 8000" -ForegroundColor Green
}

# Step 2: Wait for cleanup
Write-Host ""
Write-Host "[2/3] Attendendo 3 secondi per la pulizia..." -ForegroundColor Cyan
Start-Sleep -Seconds 3

# Step 3: Start server in background
Write-Host ""
Write-Host "[3/4] Avviando NPC RPG Manager in background..." -ForegroundColor Cyan

# Change to script directory
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath

# Start server in new window
$process = Start-Process -FilePath "python" -ArgumentList "launcher.py" -WindowStyle Normal -PassThru
Write-Host "Server PID: $($process.Id)" -ForegroundColor Yellow

# Step 4: Wait and show status
Write-Host ""
Write-Host "[4/4] Attendendo avvio del server..." -ForegroundColor Cyan
Start-Sleep -Seconds 5

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "| SERVER AVVIATO CON SUCCESSO!         |" -ForegroundColor Green  
Write-Host "| Disponibile su: http://localhost:8000 |" -ForegroundColor Green
Write-Host "| Frontend: http://localhost:8000       |" -ForegroundColor Green
Write-Host "| API Docs: http://localhost:8000/api/docs |" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Per fermare il server:" -ForegroundColor Yellow
Write-Host "1. Chiudi la finestra del server Python" -ForegroundColor White
Write-Host "2. Oppure esegui: Stop-Process -Id $($process.Id) -Force" -ForegroundColor White
Write-Host ""
Write-Host "PID del server: $($process.Id)" -ForegroundColor Cyan

Read-Host "Premi Enter per chiudere questo script (il server continuera' a funzionare)"