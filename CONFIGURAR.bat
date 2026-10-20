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
function Get-RwfGitHubCLI([string]$InstallDirectory) {
    $folder = Join-Path $InstallDirectory 'github-cli'
    $cli = Join-Path $folder 'gh.exe'
    if (Test-Path -LiteralPath $cli) { return $cli }
    Write-Host 'A preparar o login no navegador (GitHub CLI oficial)...' -ForegroundColor Cyan
    $version = '2.65.0'
    $asset = "gh_${version}_windows_amd64.zip"
    $base = "https://github.com/cli/cli/releases/download/v$version"
    $work = Join-Path ([IO.Path]::GetTempPath()) ('rwf-gh-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $work | Out-Null
    try {
        $zip = Join-Path $work $asset
        Invoke-WebRequest -UseBasicParsing -Uri "$base/$asset" -OutFile $zip -TimeoutSec 180
        $checksums = Join-Path $work 'checksums.txt'
        Invoke-WebRequest -UseBasicParsing -Uri "$base/gh_${version}_checksums.txt" -OutFile $checksums -TimeoutSec 180
        $entries = @(Get-Content -LiteralPath $checksums | Where-Object { $_ -match ('\s+' + [regex]::Escape($asset) + '$') })
        if ($entries.Count -ne 1) { throw 'Checksum GitHub CLI indisponivel.' }
        $expected = ($entries[0] -split '\s+')[0]
        if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne $expected) { throw 'Download do GitHub CLI corrompido. Tente novamente.' }
        Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $work 'extracted')
        $binaries = @(Get-ChildItem -LiteralPath (Join-Path $work 'extracted') -Filter gh.exe -Recurse -File)
        if ($binaries.Count -ne 1) { throw 'Pacote GitHub CLI invalido.' }
        New-Item -ItemType Directory -Path $folder -Force | Out-Null
        Copy-Item -LiteralPath $binaries[0].FullName -Destination $cli
    } finally {
        Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
    }
    return $cli
}

function Get-GitHubAccessToken([string]$InstallDirectory) {
    # Automation can supply its existing secret; players use the browser flow.
    if ($env:RWF_GITHUB_TOKEN) { return $env:RWF_GITHUB_TOKEN }
    $cli = Get-RwfGitHubCLI $InstallDirectory
    $oldConfig = $env:GH_CONFIG_DIR
    $oldToken = $env:GH_TOKEN
    $oldGitHubToken = $env:GITHUB_TOKEN
    try {
        $env:GH_CONFIG_DIR = Join-Path $InstallDirectory 'github-auth'
        $env:GH_TOKEN = $null
        $env:GITHUB_TOKEN = $null
        $savedPreference = $ErrorActionPreference
        try {
            $ErrorActionPreference = 'Continue'
            & $cli auth status --hostname github.com 1>$null 2>$null
            $tokenExit = $LASTEXITCODE
            $token = $null
            if ($tokenExit -eq 0) {
                $token = & $cli auth token --hostname github.com 2>$null
                $tokenExit = $LASTEXITCODE
            }
        } finally { $ErrorActionPreference = $savedPreference }
        if ($tokenExit -ne 0 -or -not $token) {
            Write-Host 'Entre na sua conta GitHub pelo navegador.' -ForegroundColor Green
            Write-Host 'Copie o codigo mostrado abaixo e autorize o GitHub CLI com a conta que tem acesso ao jogo.'
            & $cli auth login --hostname github.com --git-protocol https --web | Out-Host
            if ($LASTEXITCODE -ne 0) { throw 'O login nao foi concluido. Execute o instalador novamente para tentar outra vez.' }
            $token = & $cli auth token --hostname github.com
            if ($LASTEXITCODE -ne 0 -or -not $token) { throw 'Nao foi possivel obter a sessao GitHub.' }
        }
        return ([string]$token).Trim()
    } finally {
        $env:GH_CONFIG_DIR = $oldConfig
        $env:GH_TOKEN = $oldToken
        $env:GITHUB_TOKEN = $oldGitHubToken
    }
}

function Download-GitHubSource([string]$Repository, [string]$Branch, [string]$Destination, [string]$InstallDirectory) {
    if (-not $InstallDirectory) {
        $InstallDirectory = if ($env:RWF_INSTALL_ROOT) { $env:RWF_INSTALL_ROOT } else { Join-Path $env:LOCALAPPDATA 'RapWithFriends' }
    }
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
    $token = Get-GitHubAccessToken $InstallDirectory
    try {
        $headers.Authorization = 'Bearer ' + $token
        Invoke-WebRequest -UseBasicParsing -Uri $url -Headers $headers -OutFile $Destination -TimeoutSec 180
    } catch {
        throw 'O GitHub recusou o download. Confirme o ramo main e se a conta autorizada tem acesso ao repositorio privado.'
    } finally {
        $headers.Remove('Authorization')
        $token = $null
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
    Download-GitHubSource $repository $branch $zip $root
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
