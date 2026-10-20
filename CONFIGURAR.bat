@echo off
setlocal
set "RWF_BOOTSTRAP_SELF=%~f0"
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -Command "$s=[IO.File]::ReadAllText($env:RWF_BOOTSTRAP_SELF); & ([scriptblock]::Create(($s -split '(?m)^#==POWERSHELL==\r?$',2)[1]))"
set "RWF_EXIT=%ERRORLEVEL%"
if not "%RWF_EXIT%"=="0" if not "%RWF_NO_PAUSE%"=="1" pause
exit /b %RWF_EXIT%
#==POWERSHELL==
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

# Filled with owner/repository when the GitHub download is published.
$DefaultRepository = 'guigo-s/Rap-with-Friends'
$DefaultBranch = 'main'
$work = $null

# BEGIN GITHUB DOWNLOAD
# Included verbatim in CONFIGURAR.bat so that one file is enough to install.
function Download-GitHubSource([string]$Repository, [string]$Branch, [string]$Destination) {
    $url = 'https://api.github.com/repos/' + $Repository + '/zipball/' + [uri]::EscapeDataString($Branch)
    $headers = @{
        Accept = 'application/vnd.github+json'
        'User-Agent' = 'Rap-with-Friends-Installer'
        'X-GitHub-Api-Version' = '2022-11-28'
    }
    try {
        Invoke-WebRequest -UseBasicParsing -Uri $url -Headers $headers -OutFile $Destination -TimeoutSec 180
        return
    } catch {
        $status = 0
        if ($_.Exception.Response) { $status = [int]$_.Exception.Response.StatusCode }
        if ($status -notin @(401, 403, 404)) { throw 'Nao foi possivel contactar o GitHub. Confirme a internet e tente novamente.' }
    }
    Write-Host 'O GitHub requer autenticacao, ou o repositorio/ramo nao existe.' -ForegroundColor Yellow
    Write-Host 'Use um token pessoal com Contents: Read para este repositorio.'
    Write-Host 'O token sera usado apenas neste processo e nao sera guardado.'
    $token = if ($env:RWF_GITHUB_TOKEN) {
        ConvertTo-SecureString -String $env:RWF_GITHUB_TOKEN -AsPlainText -Force
    } else {
        Read-Host 'Token GitHub (entrada oculta)' -AsSecureString
    }
    if ($token.Length -eq 0) { throw 'E necessario autenticar para aceder a este repositorio.' }
    $pointer = [IntPtr]::Zero
    try {
        $pointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($token)
        $headers.Authorization = 'Bearer ' + [Runtime.InteropServices.Marshal]::PtrToStringBSTR($pointer)
        Invoke-WebRequest -UseBasicParsing -Uri $url -Headers $headers -OutFile $Destination -TimeoutSec 180
    } catch {
        throw 'Download recusado. Verifique o endereco, ramo e acesso do token ao repositorio privado (Contents: Read).'
    } finally {
        $headers.Remove('Authorization')
        if ($pointer -ne [IntPtr]::Zero) { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pointer) }
        if ($token) { $token.Dispose() }
    }
}
# END GITHUB DOWNLOAD

try {
    if (-not [Environment]::Is64BitOperatingSystem) { throw 'Este instalador requer Windows de 64 bits.' }
    $root = if ($env:RWF_INSTALL_ROOT) { $env:RWF_INSTALL_ROOT } else { Join-Path $env:LOCALAPPDATA 'RapWithFriends' }
    $repository = if ($env:RWF_REPOSITORY) { $env:RWF_REPOSITORY } else { $DefaultRepository }
    $branch = if ($env:RWF_BRANCH) { $env:RWF_BRANCH } else { $DefaultBranch }
    $manifest = Join-Path $root 'installation.json'
    if (-not $repository -and (Test-Path $manifest)) {
        $saved = Get-Content -LiteralPath $manifest -Raw | ConvertFrom-Json
        $repository = $saved.repository
        if (-not $env:RWF_BRANCH) { $branch = $saved.branch }
    }
    if (-not $repository) {
        Write-Host 'Rap with Friends - primeira configuracao' -ForegroundColor Green
        $repository = Read-Host 'Repositorio GitHub (https://github.com/conta/repositorio ou conta/repositorio)'
    }
    $repository = $repository.Trim() -replace '^https://github\.com/', '' -replace '\.git/?$', ''
    $repository = $repository.TrimEnd('/')
    if ($repository -notmatch '^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$' -or $repository.Contains('..')) {
        throw 'Indique um repositorio GitHub valido: conta/repositorio.'
    }
    if ($branch -notmatch '^[A-Za-z0-9_./-]+$' -or $branch.Contains('..')) { throw 'Ramo GitHub invalido.' }
    $work = Join-Path ([IO.Path]::GetTempPath()) ('rwf-setup-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $work | Out-Null
    Write-Host "A descarregar $repository ($branch)..." -ForegroundColor Cyan
    $zip = Join-Path $work 'source.zip'
    Download-GitHubSource $repository $branch $zip
    Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $work 'source')
    $folders = @(Get-ChildItem -LiteralPath (Join-Path $work 'source') -Directory)
    if ($folders.Count -ne 1) { throw 'O arquivo GitHub tem uma estrutura inesperada.' }
    $setup = Join-Path $folders[0].FullName 'tools\windows.ps1'
    if (-not (Test-Path -LiteralPath $setup)) { throw 'O repositorio nao contem o instalador do Rap with Friends.' }
    $global:LASTEXITCODE = 0
    & $setup -Action Install -InstallRoot $root -Repository $repository -Branch $branch -SourceDirectory $folders[0].FullName
    if ($LASTEXITCODE -ne 0) { throw 'O instalador nao conseguiu concluir. Consulte o erro acima.' }
    Write-Host ''
    Write-Host "Pronto! Abra INICIAR.bat em $root" -ForegroundColor Green
    Write-Host 'Se disponivel, o atalho Rap with Friends fica no Ambiente de Trabalho.'
    if ($env:RWF_NO_PAUSE -ne '1') { Read-Host 'Carregue ENTER para terminar' | Out-Null }
}
catch {
    Write-Host "Falha na configuracao: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host 'Confirme a internet, o endereco e o acesso ao repositorio. Pode executar este ficheiro novamente.'
    exit 1
}
finally {
    if ($work -and (Test-Path -LiteralPath $work)) { Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue }
}
