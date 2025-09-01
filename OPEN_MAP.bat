@echo off

REM ======================================================================
REM FANTASY RPG WORLD MAP - Apri Mappa
REM ======================================================================

echo.
echo 🗺️  FANTASY RPG WORLD MAP - ACCESSO RAPIDO 🗺️ 
echo ==============================================
echo.

REM Controlla se il server è in esecuzione
echo 🔍 Verifica del server...
curl -s http://localhost:8000/api/health >nul 2>&1
if errorlevel 1 (
    echo ❌ Server non in esecuzione!
    echo.
    echo 🚀 Vuoi avviare il server adesso?
    choice /c SN /n /m "[S/N]: "
    if errorlevel 2 goto :end
    if errorlevel 1 (
        echo.
        echo Avvio del server...
        start "" "%~dp0START.bat"
        echo.
        echo ⏳ Attendo che il server sia pronto...
        timeout /t 8 /nobreak >nul
    )
) else (
    echo ✅ Server in esecuzione
)

echo.
echo 🌐 Apertura mappa nel browser...
echo    URL: http://localhost:8000/map
echo.

REM Apri la mappa nel browser predefinito
start "" "http://localhost:8000/map"

echo ✅ Mappa aperta!
echo.

REM Opzione per aprire anche la documentazione API
choice /c SN /n /m "Aprire anche la documentazione API? [S/N]: "
if errorlevel 2 goto :end
if errorlevel 1 (
    echo Apertura documentazione API...
    start "" "http://localhost:8000/api/docs"
)

:end
echo.
echo 👋 Fatto!
timeout /t 2 /nobreak >nul