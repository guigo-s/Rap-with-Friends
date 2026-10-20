@echo off
setlocal
set "RWF_REPAIR_SELF=%~f0"
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -Command "$s=[IO.File]::ReadAllText($env:RWF_REPAIR_SELF); & ([scriptblock]::Create(($s -split '(?m)^#==POWERSHELL==\r?$',2)[1]))"
set "RWF_EXIT=%ERRORLEVEL%"
if not "%RWF_NO_PAUSE%"=="1" pause
exit /b %RWF_EXIT%
#==POWERSHELL==
$ErrorActionPreference = 'Stop'
try {
    $root = if ($env:RWF_INSTALL_ROOT) { $env:RWF_INSTALL_ROOT } else { Join-Path $env:LOCALAPPDATA 'RapWithFriends' }
    $pth = Join-Path $root 'runtime\python312._pth'
    if (-not (Test-Path -LiteralPath $pth)) { throw 'Nao foi encontrado o Python do jogo. Execute CONFIGURAR.bat primeiro.' }
    foreach ($file in @('__init__.py', 'audio.py', 'model.py', 'visuals.py')) {
        if (-not (Test-Path -LiteralPath (Join-Path $root ("app\rapfriends\" + $file)))) {
            throw "Falta app\rapfriends\$file. Envie a pasta rapfriends completa para o GitHub e execute CONFIGURAR.bat novamente."
        }
    }
    $lines = @(Get-Content -LiteralPath $pth)
    if ($lines -notcontains '..\app') {
        $backup = $pth + '.rwf-backup'
        if (-not (Test-Path -LiteralPath $backup)) { Copy-Item -LiteralPath $pth -Destination $backup }
        ($lines + '..\app') | Set-Content -LiteralPath $pth -Encoding ASCII
    }
    Write-Host 'Corrigido! Abra INICIAR.bat novamente.' -ForegroundColor Green
    Write-Host 'Esta reparacao nao altera recordes nem precisa de token ou internet.'
} catch {
    Write-Host "Nao foi possivel corrigir: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
