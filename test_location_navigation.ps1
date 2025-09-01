# Test per la navigazione ai luoghi dalla legenda
Write-Host "🧭 Test Navigazione Luoghi - Fantasy Map" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

Write-Host "🌐 Aprendo mappa per test navigazione..." -ForegroundColor Blue  
Start-Process "http://localhost:8000/map"

Write-Host ""
Write-Host "✅ Mappa aperta! Testa la navigazione:" -ForegroundColor Yellow
Write-Host ""
Write-Host "📋 TEST DA ESEGUIRE:" -ForegroundColor Magenta
Write-Host "1. 🖱️  Clicca su un LUOGO nella sezione 'Luoghi e Personaggi'" -ForegroundColor White
Write-Host "2. 🎯  La mappa dovrebbe CENTRARSI automaticamente su quel luogo" -ForegroundColor White  
Write-Host "3. 🔴  Dovrebbe apparire un CERCHIO ROSSO lampeggiante attorno al luogo" -ForegroundColor White
Write-Host "4. 🔍  Apri Console Browser (F12) per vedere i log di debug" -ForegroundColor White
Write-Host "5. 🗺️  Prova con DIVERSI luoghi per verificare la precisione" -ForegroundColor White
Write-Host "6. 📱  Testa anche RIDIMENSIONANDO la finestra browser" -ForegroundColor White

Write-Host ""
Write-Host "🔍 Log da cercare nella Console:" -ForegroundColor Cyan
Write-Host "   - 'Navigando a: [NomeLuogo] @ (x, y)'" -ForegroundColor White
Write-Host "   - 'Centro canvas: (x, y), Luogo pixel: (x, y), Offset: (x, y)'" -ForegroundColor White

Write-Host ""
Write-Host "✅ RISULTATO ATTESO:" -ForegroundColor Green
Write-Host "   - Click → Mappa si centra sul luogo esatto" -ForegroundColor White
Write-Host "   - Cerchio rosso evidenzia il luogo per 3 secondi" -ForegroundColor White
Write-Host "   - Funziona a qualsiasi livello di zoom" -ForegroundColor White
Write-Host "   - Funziona con finestra ridimensionata" -ForegroundColor White

Write-Host ""
Write-Host "❌ SE NON FUNZIONA:" -ForegroundColor Red
Write-Host "   - La mappa non si sposta" -ForegroundColor White
Write-Host "   - Si centra nel posto sbagliato" -ForegroundColor White
Write-Host "   - Non appare il cerchio rosso" -ForegroundColor White
Write-Host "   - Errori nella console browser" -ForegroundColor White

Read-Host "Premi ENTER dopo aver completato i test"