@echo off
setlocal
set "RWF_SCRIPT=%~dp0app\tools\windows.ps1"
if not exist "%RWF_SCRIPT%" set "RWF_SCRIPT=%~dp0tools\windows.ps1"
if not exist "%RWF_SCRIPT%" (
    echo Instalacao incompleta. Execute CONFIGURAR.bat.
    pause
    exit /b 1
)
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%RWF_SCRIPT%" -Action Start
set "RWF_EXIT=%ERRORLEVEL%"
if not "%RWF_EXIT%"=="0" if not "%RWF_NO_PAUSE%"=="1" pause
exit /b %RWF_EXIT%
