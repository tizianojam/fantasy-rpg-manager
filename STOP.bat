@echo off
setlocal enabledelayedexpansion

REM ======================================================================
REM FANTASY RPG WORLD MAP - Script di Stop
REM ======================================================================

echo.
echo 🛑 FANTASY RPG WORLD MAP - STOP 🛑
echo ===================================
echo.

echo 🔍 Ricerca processi Python in esecuzione...

REM Trova processi Python che potrebbero essere il nostro server
for /f "tokens=1,2" %%a in ('tasklist /fi "imagename eq python.exe" /fo csv ^| findstr /v "PID"') do (
    set "process_name=%%a"
    set "process_pid=%%b"
    
    REM Rimuovi le virgolette
    set "process_name=!process_name:"=!"
    set "process_pid=!process_pid:"=!"
    
    echo Trovato processo Python PID: !process_pid!
)

REM Trova processo specifico launcher.py o main.py
echo.
echo 🎯 Ricerca processo del server Fantasy RPG...

REM Usa wmic per trovare processi Python con command line specifiche
wmic process where "name='python.exe' and (commandline like '%%launcher.py%%' or commandline like '%%main.py%%' or commandline like '%%uvicorn%%' or commandline like '%%fastapi%%')" get processid,commandline /format:csv 2>nul | findstr /v "Node" | findstr /v "CommandLine" | findstr /v "^$" > temp_processes.txt

set "found_processes=0"

if exist temp_processes.txt (
    for /f "tokens=2,3 delims=," %%a in (temp_processes.txt) do (
        if not "%%b"=="" (
            echo Processo trovato: PID %%b - %%a
            set /a found_processes+=1
            
            echo Terminazione processo PID %%b...
            taskkill /pid %%b /f >nul 2>&1
            if errorlevel 1 (
                echo ❌ Errore terminando processo %%b
            ) else (
                echo ✅ Processo %%b terminato
            )
        )
    )
    del temp_processes.txt >nul 2>&1
)

if !found_processes! equ 0 (
    echo ⚠️  Nessun processo del server Fantasy RPG trovato in esecuzione
    echo.
    echo 🔍 Termino tutti i processi Python come alternativa...
    
    REM Come fallback, termina tutti i processi python.exe
    taskkill /im python.exe /f >nul 2>&1
    if errorlevel 1 (
        echo ℹ️  Nessun processo Python da terminare
    ) else (
        echo ✅ Processi Python terminati
    )
) else (
    echo.
    echo ✅ Terminati !found_processes! processo/i del server Fantasy RPG
)

REM Controlla se ci sono ancora processi in ascolto sulla porta 8000
echo.
echo 🔍 Verifica porta 8000...
netstat -an | findstr ":8000" >nul 2>&1
if errorlevel 1 (
    echo ✅ Porta 8000 libera
) else (
    echo ⚠️  Porta 8000 ancora in uso
    echo    Potrebbe essere necessario aspettare qualche secondo
    
    REM Trova e termina processo che usa la porta 8000
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000"') do (
        echo Terminazione processo su porta 8000 - PID: %%a
        taskkill /pid %%a /f >nul 2>&1
    )
)

echo.
echo 🏁 Operazione di stop completata
echo.

REM Opzione per aprire Task Manager
choice /c SN /n /m "Aprire Task Manager per verifica manuale? [S/N]: "
if errorlevel 2 goto :end
if errorlevel 1 (
    echo Apertura Task Manager...
    start taskmgr
)

:end
echo.
pause