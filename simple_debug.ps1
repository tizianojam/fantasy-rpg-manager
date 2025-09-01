# Script semplice per debug texture system
Write-Host "🔄 Aprendo sistema di debug texture..." -ForegroundColor Green

# Apri il debug system
Start-Process "http://localhost:8000/debug"

Write-Host "✅ Debug system aperto in browser" -ForegroundColor Green
Write-Host "🔍 Istruzioni:" -ForegroundColor Yellow
Write-Host "1. Clicca 'Carica e Analizza Texture'" -ForegroundColor White
Write-Host "2. Clicca 'Genera Test Mappa'" -ForegroundColor White  
Write-Host "3. Clicca 'Test Tile Singoli'" -ForegroundColor White
Write-Host "4. Clicca 'Genera File Debug' per scaricare report" -ForegroundColor White
Write-Host ""
Write-Host "🌐 Altri endpoint utili:" -ForegroundColor Cyan
Write-Host "   - Mappa: http://localhost:8000/map" -ForegroundColor White
Write-Host "   - NPC:   http://localhost:8000/" -ForegroundColor White
Write-Host "   - API:   http://localhost:8000/api/docs" -ForegroundColor White

Read-Host "Premi ENTER per terminare"