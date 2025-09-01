# NPC RPG Manager - Stop Server Script
Write-Host "================================" -ForegroundColor Red
Write-Host "NPC RPG Manager - Stop Server" -ForegroundColor Red
Write-Host "================================" -ForegroundColor Red
Write-Host ""

Write-Host "Terminando tutti i server NPC..." -ForegroundColor Yellow

# Kill processes using port 8000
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
                Write-Host "Impossibile terminare PID $processId" -ForegroundColor Yellow
            }
        }
    }
    Write-Host ""
    Write-Host "Server terminato!" -ForegroundColor Green
} else {
    Write-Host "Nessun server trovato in esecuzione sulla porta 8000" -ForegroundColor Green
}

Write-Host ""
Read-Host "Premi Enter per chiudere"