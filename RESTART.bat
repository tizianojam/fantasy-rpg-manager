@echo off
setlocal enabledelayedexpansion

REM ======================================================================
REM FANTASY RPG WORLD MAP - Script di Riavvio
REM ======================================================================

echo.
echo 🔄 FANTASY RPG WORLD MAP - RIAVVIO 🔄
echo ====================================
echo.

echo 🛑 Fase 1: Stop del server...
call "%~dp0STOP.bat"

echo.
echo ⏳ Attendo 3 secondi prima del riavvio...
timeout /t 3 /nobreak >nul

echo.
echo 🚀 Fase 2: Riavvio del server...
call "%~dp0START.bat"