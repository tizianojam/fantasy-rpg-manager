@echo off
echo ================================
echo NPC RPG Manager - Stop Server
echo ================================

echo.
echo Terminando tutti i processi NPC Server...

REM Kill by window title
taskkill /F /FI "WindowTitle eq NPC Server*" 2>nul

REM Kill processes using port 8000
echo.
echo Terminando processi sulla porta 8000...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000') do (
    echo Terminando processo PID: %%a
    taskkill /PID %%a /F 2>nul
)

echo.
echo Server fermato!
pause