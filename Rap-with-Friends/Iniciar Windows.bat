@echo off
setlocal
cd /d "%~dp0"
title Rap with Friends
echo Rap with Friends - Preparar o palco...
if exist ".venv\Scripts\python.exe" goto dependencies
py -3 --version >nul 2>&1
if not errorlevel 1 (
    py -3 -m venv .venv
) else (
    python --version >nul 2>&1
    if errorlevel 1 goto missingpython
    python -m venv .venv
)
if errorlevel 1 goto failed
:dependencies
".venv\Scripts\python.exe" -c "import pygame" >nul 2>&1
if not errorlevel 1 goto play
echo A instalar Pygame. E necessaria internet apenas nesta etapa.
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
:play
".venv\Scripts\python.exe" main.py
if errorlevel 1 goto failed
exit /b 0
:missingpython
echo Instale Python 3.10 ou superior de https://www.python.org/downloads/windows/
echo Durante a instalacao, selecione Add python.exe to PATH.
pause
exit /b 1
:failed
echo Nao foi possivel iniciar. Consulte o erro acima e o ficheiro LEIA-ME.md.
pause
exit /b 1
