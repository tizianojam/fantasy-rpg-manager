# Script per testare gli edifici RPG sulla mappa
Write-Host "🏠 Test Edifici RPG - Fantasy Map" -ForegroundColor Green
Write-Host "=================================" -ForegroundColor Green

Write-Host "🌐 Aprendo mappa con edifici RPG..." -ForegroundColor Blue  
Start-Process "http://localhost:8000/map"

Write-Host ""
Write-Host "✅ Mappa aperta! Controlla visivamente:" -ForegroundColor Yellow
Write-Host "🏠 Gli edifici dovrebbero apparire come strutture 2-4x quadratini" -ForegroundColor White
Write-Host "🎨 Le texture degli edifici dovrebbero essere solide (non trasparenti)" -ForegroundColor White  
Write-Host "📍 Gli edifici dovrebbero essere vicini ai punti delle location" -ForegroundColor White
Write-Host "🏰 Tipi di edifici basati sui nomi delle location:" -ForegroundColor White
Write-Host "   - Taverne/Locande → Edificio taverna (4x3)" -ForegroundColor Cyan
Write-Host "   - Templi/Cattedrali → Tempio (4x4)" -ForegroundColor Cyan  
Write-Host "   - Torri → Torre alta (2x4)" -ForegroundColor Cyan
Write-Host "   - Negozi/Mercati → Negozio (3x2)" -ForegroundColor Cyan
Write-Host "   - Case → Varie dimensioni (2x2, 3x2, 3x3)" -ForegroundColor Cyan
Write-Host "   - Fattorie → Fienile (3x3)" -ForegroundColor Cyan

Write-Host ""
Write-Host "🔍 Apri la Console del Browser (F12) per vedere:" -ForegroundColor Magenta
Write-Host "   - 'Generati X edifici RPG'" -ForegroundColor White
Write-Host "   - Lista dettagliata degli edifici con posizioni" -ForegroundColor White

Write-Host ""
Write-Host "🌐 Altri endpoint per debug:" -ForegroundColor Yellow
Write-Host "   - Debug: http://localhost:8000/debug" -ForegroundColor White
Write-Host "   - NPC:   http://localhost:8000/" -ForegroundColor White

Read-Host "Premi ENTER per terminare"