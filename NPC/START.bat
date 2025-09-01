@echo off
cd /d "%~dp0"
echo ======================================
echo 🎲 NPC RPG Manager - Avvio Applicazione
echo ======================================
echo.

:: Verifica Python
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ❌ ERRORE: Python non trovato!
    echo.
    echo Per utilizzare questa applicazione è necessario avere Python installato.
    echo Puoi scaricare Python da: https://www.python.org/downloads/
    echo.
    echo Assicurati di selezionare "Aggiungi Python al PATH" durante l'installazione.
    pause
    exit /b
)

echo ✅ Python trovato
echo.

:: Verifica le dipendenze necessarie
echo 🔍 Verifica dipendenze...
python -c "import fastapi, uvicorn, sqlalchemy, requests, pydantic" >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo 📦 Installazione delle dipendenze necessarie...
    
    :: Installa le dipendenze
    pip install -r requirements.txt
    
    :: Verifica se l'installazione è riuscita
    python -c "import fastapi, uvicorn, sqlalchemy, requests, pydantic" >nul 2>&1
    if %ERRORLEVEL% NEQ 0 (
        echo.
        echo ⚠️ ATTENZIONE: Alcune dipendenze non sono state installate correttamente.
        echo L'applicazione potrebbe non funzionare correttamente.
        pause
    )
)

echo ✅ Dipendenze verificate
echo.

:: Inizializza database se non esiste
echo 🗄️ Inizializzazione database...
if not exist "database\npcs.db" (
    echo 🚀 Primo avvio - Creazione database e dati di esempio...
    python setup_database.py
    if %ERRORLEVEL% NEQ 0 (
        echo ❌ Errore nell'inizializzazione del database
        pause
        exit /b
    )
    echo ✅ Database inizializzato con NPCs di esempio
) else (
    echo ✅ Database esistente trovato
)
echo.

:: Controlla se Ollama è in esecuzione
echo 🤖 Controllo connessione Ollama...
python -c "import requests; requests.get('http://localhost:11434/api/version', timeout=2)" >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ⚠️ ATTENZIONE: Ollama server non raggiungibile su localhost:11434
    echo.
    echo Per utilizzare le funzionalità di chat AI, assicurati che:
    echo 1. Ollama sia installato: https://ollama.ai/
    echo 2. Ollama sia in esecuzione: ollama serve
    echo 3. Almeno un modello sia scaricato: ollama pull llama2
    echo.
    echo L'applicazione si avvierà comunque, ma la chat AI non sarà disponibile.
    echo Premi un tasto per continuare...
    pause >nul
) else (
    echo ✅ Ollama server raggiungibile
)
echo.

:: Avvia l'applicazione
echo 🚀 Avvio NPC RPG Manager...
echo.
echo 📍 Server sarà disponibile su: http://localhost:8000
echo 📚 Documentazione API: http://localhost:8000/api/docs
echo.
echo ⌨️  Premi Ctrl+C per fermare il server
echo ======================================
echo.

:: Apri il browser automaticamente (opzionale)
start http://localhost:8000

:: Avvia il server FastAPI
python launcher.py

echo.
echo 👋 Applicazione chiusa
pause