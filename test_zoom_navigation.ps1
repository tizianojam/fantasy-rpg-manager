# Test specifico per navigazione con zoom attivo
Write-Host "🔍 Test Navigazione + Zoom" -ForegroundColor Green
Write-Host "===========================" -ForegroundColor Green

Write-Host "🌐 Aprendo mappa per test zoom + navigazione..." -ForegroundColor Blue  
Start-Process "http://localhost:8000/map"

Write-Host ""
Write-Host "✅ Mappa aperta! Test ZOOM + NAVIGAZIONE:" -ForegroundColor Yellow
Write-Host ""
Write-Host "🎯 PROCEDURA TEST CRITICA:" -ForegroundColor Magenta
Write-Host ""
Write-Host "FASE 1 - ZOOM OFF:" -ForegroundColor White
Write-Host "1. 🖱️ CLICCA su un luogo nella legenda" -ForegroundColor Cyan
Write-Host "2. ✅ VERIFICA: si centra correttamente (zoom = 1)" -ForegroundColor Green
Write-Host ""
Write-Host "FASE 2 - ZOOM IN:" -ForegroundColor White
Write-Host "3. 🔍 USA ROTELLA per ZOOM IN (2x-3x)" -ForegroundColor Cyan
Write-Host "4. 🖱️ CLICCA su un ALTRO luogo lontano" -ForegroundColor Cyan
Write-Host "5. ✅ VERIFICA CRITICA:" -ForegroundColor Green
Write-Host "   • Luogo si centra correttamente (NON angolo alto-sinistra)" -ForegroundColor White
Write-Host "   • Zoom rimane attivo" -ForegroundColor White
Write-Host "   • Vista rimane dentro i confini" -ForegroundColor White
Write-Host ""
Write-Host "FASE 3 - ZOOM ALTO:" -ForegroundColor White
Write-Host "6. 🔍 ZOOM IN ancora di più (4x-5x)" -ForegroundColor Cyan
Write-Host "7. 🖱️ CLICCA su un ALTRO luogo" -ForegroundColor Cyan
Write-Host "8. ✅ VERIFICA: centratura precisa anche a zoom alto" -ForegroundColor Green
Write-Host ""
Write-Host "FASE 4 - ZOOM OUT:" -ForegroundColor White
Write-Host "9. 🔍 USA ROTELLA per ZOOM OUT (0.5x)" -ForegroundColor Cyan
Write-Host "10. 🖱️ CLICCA su un luogo" -ForegroundColor Cyan
Write-Host "11. ✅ VERIFICA: funziona anche a zoom basso" -ForegroundColor Green

Write-Host ""
Write-Host "✅ SUCCESSO SE:" -ForegroundColor Green
Write-Host "   • A OGNI zoom, click luogo → luogo appare CENTRATO" -ForegroundColor White
Write-Host "   • Mai finisce in alto-sinistra" -ForegroundColor White
Write-Host "   • Zoom sempre preservato" -ForegroundColor White
Write-Host "   • Confini sempre rispettati" -ForegroundColor White

Write-Host ""
Write-Host "❌ FALLIMENTO SE:" -ForegroundColor Red
Write-Host "   • Con zoom attivo → sempre alto-sinistra" -ForegroundColor White
Write-Host "   • Luogo non centrato correttamente" -ForegroundColor White
Write-Host "   • Zoom si resetta inaspettatamente" -ForegroundColor White
Write-Host "   • Mappa esce dai confini" -ForegroundColor White

Write-Host ""
Write-Host "🔍 Console Browser (F12) - Debug Zoom:" -ForegroundColor Yellow
Write-Host "   - 'Target: (x, y), Centro: (x, y), Scale: [valore]'" -ForegroundColor White
Write-Host "   - 'Desired offset (prima scala): (x, y)'" -ForegroundColor White
Write-Host "   - 'Offset final: (x, y), Limiti X: [...], Y: [...]'" -ForegroundColor White
Write-Host ""
Write-Host "🔧 CORREZIONE APPLICATA:" -ForegroundColor Cyan
Write-Host "   • Transform: scale(z) translate(x, y)" -ForegroundColor White
Write-Host "   • Offset calcolato: (centerX - targetX) / scale" -ForegroundColor White
Write-Host "   • Limiti nello spazio scalato" -ForegroundColor White

Read-Host "Premi ENTER dopo aver testato tutti i livelli di zoom"