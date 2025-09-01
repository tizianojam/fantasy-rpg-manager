# Test per navigazione senza reset zoom
Write-Host "🔍 Test Navigazione SENZA Reset Zoom" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green

Write-Host "🌐 Aprendo mappa aggiornata..." -ForegroundColor Blue  
Start-Process "http://localhost:8000/map"

Write-Host ""
Write-Host "✅ Mappa aperta! Testa la navigazione migliorata:" -ForegroundColor Yellow
Write-Host ""
Write-Host "🧪 PROCEDURA TEST:" -ForegroundColor Magenta
Write-Host "1. 🔍 Fai ZOOM IN su una zona della mappa" -ForegroundColor White
Write-Host "2. 🖱️ Clicca su un LUOGO nella legenda (Luoghi e Personaggi)" -ForegroundColor White
Write-Host "3. ✅ La mappa deve CENTRARSI sul luogo MA mantenere il LIVELLO DI ZOOM" -ForegroundColor Cyan
Write-Host "4. 🔄 Ripeti con diversi livelli di zoom (zoom in, zoom out)" -ForegroundColor White
Write-Host "5. 🎯 Prova con luoghi in diverse zone della mappa" -ForegroundColor White

Write-Host ""
Write-Host "✅ COMPORTAMENTO CORRETTO:" -ForegroundColor Green
Write-Host "   • Zoom in → Click luogo → Si centra MA zoom rimane alto" -ForegroundColor White
Write-Host "   • Zoom out → Click luogo → Si centra MA zoom rimane basso" -ForegroundColor White
Write-Host "   • Zoom normale → Click luogo → Si centra con zoom normale" -ForegroundColor White
Write-Host "   • Cerchio rosso appare sempre sul luogo giusto" -ForegroundColor White

Write-Host ""
Write-Host "❌ COMPORTAMENTO SCORRETTO (da segnalare):" -ForegroundColor Red
Write-Host "   • Zoom cambia durante la navigazione" -ForegroundColor White
Write-Host "   • Mappa non si centra correttamente" -ForegroundColor White
Write-Host "   • Va fuori confini" -ForegroundColor White

Write-Host ""
Write-Host "🔍 Console Browser (F12) - Log attesi:" -ForegroundColor Cyan
Write-Host "   - 'Navigando a: [nome] @ (x, y) - Zoom attuale: [valore]'" -ForegroundColor White
Write-Host "   - Il valore zoom deve rimanere costante tra navigazioni" -ForegroundColor White

Write-Host ""
Write-Host "📋 ESEMPIO SCENARIO:" -ForegroundColor Yellow
Write-Host "   1. Zoom 2.0 → Click Taverna → Zoom deve rimanere 2.0" -ForegroundColor White
Write-Host "   2. Zoom 0.5 → Click Tempio → Zoom deve rimanere 0.5" -ForegroundColor White

Read-Host "Premi ENTER dopo aver testato la navigazione"