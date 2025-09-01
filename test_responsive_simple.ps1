# Script semplificato per testare la mappa responsiva
Write-Host "🧪 Test Mappa Responsiva" -ForegroundColor Green

Write-Host "🌐 Aprendo mappa..." -ForegroundColor Blue
Start-Process "http://localhost:8000/map"

Write-Host "✅ La mappa dovrebbe ora essere aperta nel browser." -ForegroundColor Green
Write-Host ""
Write-Host "🔍 TEST DA ESEGUIRE MANUALMENTE:" -ForegroundColor Yellow
Write-Host "1. Verifica che la mappa si carichi correttamente" -ForegroundColor White
Write-Host "2. Ridimensiona la finestra del browser - la mappa deve adattarsi" -ForegroundColor White
Write-Host "3. Testa i tooltip passando il mouse sui terreni" -ForegroundColor White
Write-Host "4. Clicca sulle location (punti colorati) per i popup" -ForegroundColor White
Write-Host "5. Trascina per fare pan della mappa" -ForegroundColor White
Write-Host "6. Usa la rotella per zoom in/out" -ForegroundColor White
Write-Host "7. Ridimensiona nuovamente la finestra durante zoom" -ForegroundColor White
Write-Host ""
Write-Host "🌐 Endpoint disponibili:" -ForegroundColor Cyan
Write-Host "   - Mappa: http://localhost:8000/map" -ForegroundColor White
Write-Host "   - Debug: http://localhost:8000/debug" -ForegroundColor White
Write-Host "   - NPC:   http://localhost:8000/" -ForegroundColor White

Read-Host "Premi ENTER per terminare"