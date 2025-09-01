# Test specifico per confini con diversi livelli di zoom
Write-Host "🔍 Test Confini con Zoom Multipli" -ForegroundColor Green
Write-Host "==================================" -ForegroundColor Green

Write-Host "🌐 Aprendo mappa per test confini zoom..." -ForegroundColor Blue  
Start-Process "http://localhost:8000/map"

Write-Host ""
Write-Host "✅ Mappa aperta! Test CRITICI da eseguire:" -ForegroundColor Yellow
Write-Host ""
Write-Host "🧪 SEQUENZA TEST CONFINI:" -ForegroundColor Magenta
Write-Host ""
Write-Host "📍 TEST 1 - ZOOM NORMALE:" -ForegroundColor White
Write-Host "   1. Lascia zoom a 1.0 (normale)" -ForegroundColor Cyan
Write-Host "   2. Clicca vari luoghi nella legenda" -ForegroundColor Cyan
Write-Host "   3. ✅ Deve restare sempre nei confini" -ForegroundColor Green
Write-Host ""
Write-Host "📍 TEST 2 - ZOOM ALTO:" -ForegroundColor White
Write-Host "   1. Fai zoom IN fino a 2.0-3.0x" -ForegroundColor Cyan
Write-Host "   2. Clicca luoghi LONTANI dalla vista corrente" -ForegroundColor Cyan
Write-Host "   3. ✅ Deve centrare SENZA uscire dai confini" -ForegroundColor Green
Write-Host ""
Write-Host "📍 TEST 3 - ZOOM BASSO:" -ForegroundColor White
Write-Host "   1. Fai zoom OUT fino a 0.5x" -ForegroundColor Cyan
Write-Host "   2. Clicca vari luoghi" -ForegroundColor Cyan
Write-Host "   3. ✅ Deve centrare mantenendo zoom basso" -ForegroundColor Green
Write-Host ""
Write-Host "📍 TEST 4 - ZOOM ESTREMO:" -ForegroundColor White
Write-Host "   1. Fai zoom IN massimo (5.0x)" -ForegroundColor Cyan
Write-Host "   2. Clicca luoghi agli ANGOLI della mappa" -ForegroundColor Cyan
Write-Host "   3. ✅ Non deve MAI mostrare zone vuote/nere" -ForegroundColor Green

Write-Host ""
Write-Host "✅ COMPORTAMENTI CORRETTI:" -ForegroundColor Green
Write-Host "   • Zoom preservato durante navigazione" -ForegroundColor White
Write-Host "   • Nessuna zona vuota/nera visibile" -ForegroundColor White
Write-Host "   • Centratura precisa sul luogo" -ForegroundColor White
Write-Host "   • Trascinamento limitato ai confini" -ForegroundColor White

Write-Host ""
Write-Host "❌ PROBLEMI DA SEGNALARE:" -ForegroundColor Red
Write-Host "   • Zone nere/vuote visibili" -ForegroundColor White
Write-Host "   • Mappa esce dai confini durante navigazione" -ForegroundColor White
Write-Host "   • Zoom cambia inaspettatamente" -ForegroundColor White
Write-Host "   • Luoghi non raggiungibili a zoom alto" -ForegroundColor White

Write-Host ""
Write-Host "💡 SUGGERIMENTO:" -ForegroundColor Yellow
Write-Host "   Testa PRIMA gli angoli della mappa a zoom alto!" -ForegroundColor White

Read-Host "Premi ENTER dopo aver completato tutti i test zoom"