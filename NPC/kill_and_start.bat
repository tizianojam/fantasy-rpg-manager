@echo off
echo ====================================
echo NPC RPG Manager - Kill and Restart
echo ====================================

echo.
echo [1/4] Terminando processi Python sulla porta 8000...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000') do (
    echo Terminando processo PID: %%a
    taskkill /PID %%a /F 2>nul
)

echo.
echo [2/4] Attendendo 2 secondi per la pulizia...
timeout /t 2 /nobreak >nul

echo.
echo [3/4] Avviando NPC RPG Manager in background...
start "NPC Server" python launcher.py

echo.
echo [4/4] Attendendo avvio del server...
timeout /t 5 /nobreak >nul

echo.
echo ========================================
echo ^| SERVER AVVIATO CON SUCCESSO!         ^|
echo ^| Disponibile su: http://localhost:8000 ^|
echo ^| Frontend: http://localhost:8000       ^|
echo ^| API Docs: http://localhost:8000/api/docs ^|
echo ========================================
echo.
echo Per fermare il server:
echo 1. Chiudi la finestra "NPC Server" 
echo 2. Oppure esegui: taskkill /F /FI "WindowTitle eq NPC Server*"
echo.
pause