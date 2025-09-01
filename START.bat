@echo off
setlocal enabledelayedexpansion

REM ======================================================================
REM FANTASY RPG WORLD MAP - Script di Lancio
REM ======================================================================

echo.
echo 🗺️  FANTASY RPG WORLD MAP 🗺️ 
echo ============================
echo.

REM Controlla se Python è installato
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERRORE: Python non trovato nel sistema
    echo    Installa Python da https://python.org
    pause
    exit /b 1
)

echo ✅ Python trovato: 
python --version

REM Vai nella directory NPC
cd /d "%~dp0NPC"
if errorlevel 1 (
    echo ❌ ERRORE: Directory NPC non trovata
    echo    Assicurati che la cartella NPC esista
    pause
    exit /b 1
)

echo ✅ Directory NPC trovata

REM Controlla se requirements.txt esiste e installa dipendenze
if exist "requirements.txt" (
    echo.
    echo 📦 Installazione dipendenze...
    pip install -r requirements.txt --quiet --disable-pip-version-check
    if errorlevel 1 (
        echo ❌ ERRORE: Installazione dipendenze fallita
        pause
        exit /b 1
    )
    echo ✅ Dipendenze installate
) else (
    echo ⚠️  File requirements.txt non trovato, proseguo...
)

REM Controlla se Ollama è in esecuzione
echo.
echo 🔍 Verifica Ollama...
curl -s http://localhost:11434/api/version >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Ollama non sembra essere in esecuzione
    echo    Assicurati che Ollama sia avviato su localhost:11434
    echo    Continuo comunque l'avvio...
) else (
    echo ✅ Ollama in esecuzione
)

echo.
echo 🚀 Avvio del server Fantasy RPG...
echo    Server API: http://localhost:8000/api/docs
echo    🗺️  MAPPA FANTASY: http://localhost:8000/map
echo    🔧 Gestione NPC: http://localhost:8000
echo.
echo ⏹️  Premi Ctrl+C per fermare il server
echo.
echo 💡 ACCESSO RAPIDO:
echo    - Usa OPEN_MAP.bat per aprire solo la mappa
echo    - La mappa si apre automaticamente nel browser
echo.

REM Avvia l'applicazione usando il launcher
python launcher.py

if errorlevel 1 (
    echo.
    echo ❌ ERRORE: Avvio fallito
    echo    Controlla i log sopra per dettagli
    pause
    exit /b 1
)

echo.
echo 👋 Applicazione chiusa
pause