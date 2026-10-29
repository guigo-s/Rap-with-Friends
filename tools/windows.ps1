param(
    [ValidateSet('Install', 'Update', 'Start')][string]$Action,
    [string]$InstallRoot,
    [string]$Repository,
    [string]$Branch = 'main',
    [string]$SourceDirectory
)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$PythonVersion = '3.12.10'
$maintenanceLock = $null
$gameLock = $null
$temp = $null
$stage = $null
. (Join-Path $PSScriptRoot 'github-download.ps1')

function Get-Lock([string]$Path, [string]$Message) {
    try { return [IO.File]::Open($Path, [IO.FileMode]::OpenOrCreate, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None) }
    catch { throw $Message }
}

function Invoke-Python([string[]]$PythonArgs) {
    & $script:python @PythonArgs
    if ($LASTEXITCODE -ne 0) { throw "Python terminou com erro $LASTEXITCODE. A versao atual do jogo foi mantida." }
}

function Download([string]$Url, [string]$Destination) {
    for ($attempt = 1; $attempt -le 3; $attempt++) {
        try {
            Invoke-WebRequest -UseBasicParsing -Uri $Url -OutFile $Destination -TimeoutSec 180
            return
        } catch {
            if ($attempt -eq 3) { throw }
            Write-Host "A repetir download ($attempt/3)..."
            Start-Sleep -Seconds 2
        }
    }
}

function Ensure-Python {
    $runtime = Join-Path $InstallRoot 'runtime'
    $script:python = Join-Path $runtime 'python.exe'
    if (Test-Path -LiteralPath $script:python) {
        # Repair the import paths of installations made with the first installer.
        @('python312.zip', '.', 'Lib', 'Lib\site-packages', '..\app', '..\app\.packages', 'import site') |
            Set-Content -LiteralPath (Join-Path $runtime 'python312._pth') -Encoding ASCII
        & $script:python -c 'import pip, ssl, zipfile' 2>$null
        if ($LASTEXITCODE -eq 0) { return }
        throw 'O Python local esta danificado. Feche o jogo, elimine a pasta runtime e execute CONFIGURAR.bat novamente.'
    }
    Write-Host "A preparar Python $PythonVersion portatil (sem administrador)..." -ForegroundColor Cyan
    $runtimeStage = Join-Path $temp 'runtime'
    New-Item -ItemType Directory -Path $runtimeStage | Out-Null
    $archive = Join-Path $temp 'python.zip'
    Download "https://www.python.org/ftp/python/$PythonVersion/python-$PythonVersion-embed-amd64.zip" $archive
    Expand-Archive -LiteralPath $archive -DestinationPath $runtimeStage
    # Embedded CPython deliberately isolates imports. Enable local site-packages
    # for pip, and the active app's private dependency directory for the game.
    @('python312.zip', '.', 'Lib', 'Lib\site-packages', '..\app', '..\app\.packages', 'import site') |
        Set-Content -LiteralPath (Join-Path $runtimeStage 'python312._pth') -Encoding ASCII
    $bootstrapPip = Join-Path $temp 'get-pip.py'
    Download 'https://bootstrap.pypa.io/get-pip.py' $bootstrapPip
    & (Join-Path $runtimeStage 'python.exe') $bootstrapPip --disable-pip-version-check --no-warn-script-location
    if ($LASTEXITCODE -ne 0) { throw 'Nao foi possivel instalar o pip. Verifique a ligacao a internet.' }
    Move-Item -LiteralPath $runtimeStage -Destination $runtime
}

try {
    if (-not $InstallRoot) {
        # In installed copies this script lives at root/app/tools/windows.ps1.
        $sourceRoot = Split-Path -Parent $PSScriptRoot
        $parent = Split-Path -Parent $sourceRoot
        if ((Split-Path -Leaf $sourceRoot) -eq 'app' -and (Test-Path (Join-Path $parent 'installation.json'))) {
            $InstallRoot = $parent
        } else {
            $InstallRoot = if ($env:RWF_INSTALL_ROOT) { $env:RWF_INSTALL_ROOT } else { Join-Path $env:LOCALAPPDATA 'RapWithFriends' }
        }
    }
    $InstallRoot = [IO.Path]::GetFullPath($InstallRoot)
    New-Item -ItemType Directory -Path $InstallRoot -Force | Out-Null
    $manifestPath = Join-Path $InstallRoot 'installation.json'
    $app = Join-Path $InstallRoot 'app'
    $python = Join-Path $InstallRoot 'runtime\python.exe'
    $maintenanceLock = Get-Lock (Join-Path $InstallRoot 'maintenance.lock') 'Ja existe uma configuracao ou atualizacao em curso.'
    $gameLock = Get-Lock (Join-Path $InstallRoot 'game.lock') 'Feche o jogo antes de iniciar outra copia ou atualizar.'

    if ($Action -eq 'Start') {
        if (-not (Test-Path -LiteralPath $python) -or -not (Test-Path (Join-Path $app 'main.py'))) {
            throw 'O jogo ainda nao esta instalado. Execute CONFIGURAR.bat.'
        }
        $maintenanceLock.Dispose()
        $maintenanceLock = $null
        # Keep the game lock held by this process until Python exits.
        $env:RWF_DATA_DIR = $InstallRoot
        Push-Location $app
        try {
            & $python (Join-Path $app 'main.py')
            if ($LASTEXITCODE -ne 0) { throw "O jogo terminou com erro $LASTEXITCODE." }
        } finally { Pop-Location }
        exit 0
    }

    if ($Action -eq 'Update') {
        if (-not (Test-Path -LiteralPath $manifestPath)) { throw 'Execute CONFIGURAR.bat antes de atualizar.' }
        $saved = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
        $Repository = $saved.repository
        $Branch = $saved.branch
    }
    if ($Repository -notmatch '^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$' -or $Repository.Contains('..')) { throw 'Repositorio invalido.' }
    if ($Branch -notmatch '^[A-Za-z0-9_./-]+$' -or $Branch.Contains('..')) { throw 'Ramo invalido.' }
    $temp = Join-Path ([IO.Path]::GetTempPath()) ('rwf-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $temp | Out-Null
    if (-not $SourceDirectory) {
        Write-Host "A procurar a versao mais recente em $Repository ($Branch)..." -ForegroundColor Cyan
        $zip = Join-Path $temp 'source.zip'
        Download-GitHubSource $Repository $Branch $zip $InstallRoot
        Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $temp 'source')
        $folders = @(Get-ChildItem -LiteralPath (Join-Path $temp 'source') -Directory)
        if ($folders.Count -ne 1) { throw 'Arquivo GitHub invalido.' }
        $SourceDirectory = $folders[0].FullName
    }
    foreach ($file in @('main.py', 'requirements.txt', 'CONFIGURAR.bat', 'INICIAR.bat', 'ATUALIZAR.bat', 'rapfriends\__init__.py', 'rapfriends\jogo.py', 'rapfriends\telas.py', 'rapfriends\config.py', 'rapfriends\idioma.py', 'rapfriends\entrada.py', 'tools\smoke_test.py', 'assets\ui\game.ico', 'rapfriends\audio.py', 'rapfriends\model.py', 'rapfriends\visuals.py', 'tools\windows.ps1', 'tools\verify_install.py', 'tools\github-download.ps1')) {
        if (-not (Test-Path -LiteralPath (Join-Path $SourceDirectory $file))) { throw "Download incompleto: falta $file." }
    }
    if (-not (Test-Path -LiteralPath (Join-Path $SourceDirectory 'charts\catalog.json'))) {
        throw 'Download incompleto: falta o catalogo de musicas.'
    }
    $stage = Join-Path $InstallRoot ('stage-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $stage | Out-Null
    Get-ChildItem -LiteralPath $SourceDirectory -Force |
        Where-Object { $_.Name -notin @('.git', '.venv', '.packages', '__pycache__', '.userdata') } |
        Copy-Item -Destination $stage -Recurse -Force
    Ensure-Python
    Write-Host 'A instalar as dependencias da nova versao...' -ForegroundColor Cyan
    Invoke-Python @('-m', 'pip', 'install', '--disable-pip-version-check', '--no-warn-script-location', '--only-binary=:all:', '--target', (Join-Path $stage '.packages'), '-r', (Join-Path $stage 'requirements.txt'))
    # Validate fresh dependencies instead of those from the currently active app.
    Invoke-Python @((Join-Path $stage 'tools\verify_install.py'), $stage)

    # Switch only after download, dependency installation and checks succeed.
    # app.previous is the entire last working source and its dependencies.
    $previous = Join-Path $InstallRoot 'app.previous'
    if (Test-Path -LiteralPath $previous) { Remove-Item -LiteralPath $previous -Recurse -Force }
    $hadApp = Test-Path -LiteralPath $app
    if ($hadApp) { Move-Item -LiteralPath $app -Destination $previous }
    try {
        Move-Item -LiteralPath $stage -Destination $app
        $stage = $null
    } catch {
        if ($hadApp) { Move-Item -LiteralPath $previous -Destination $app }
        throw
    }
    foreach ($launcher in @('CONFIGURAR.bat', 'INICIAR.bat', 'ATUALIZAR.bat')) {
        Copy-Item -LiteralPath (Join-Path $app $launcher) -Destination (Join-Path $InstallRoot $launcher) -Force
    }
    @{repository=$Repository; branch=$Branch; installedAt=[DateTime]::UtcNow.ToString('o'); python=$PythonVersion} |
        ConvertTo-Json | Set-Content -LiteralPath $manifestPath -Encoding UTF8
    # A missing desktop must not turn a successful installation into a failure.
    try {
        $desktop = [Environment]::GetFolderPath('Desktop')
        if ($desktop -and (Test-Path -LiteralPath $desktop)) {
            $shell = New-Object -ComObject WScript.Shell
            $shortcut = $shell.CreateShortcut((Join-Path $desktop 'Rap with Friends.lnk'))
            $shortcut.TargetPath = Join-Path $InstallRoot 'INICIAR.bat'
            $shortcut.WorkingDirectory = $InstallRoot
            $shortcut.IconLocation = (Join-Path $app 'assets\ui\game.ico') + ',0'
            $shortcut.Save()
        }
    } catch { Write-Host 'Atalho nao criado; pode abrir INICIAR.bat na pasta do jogo.' }
    Write-Host "Instalacao pronta em $InstallRoot" -ForegroundColor Green
    Write-Host 'Recordes mantidos. Use INICIAR.bat para jogar e ATUALIZAR.bat para obter novidades.'
}
catch {
    Write-Host "Erro: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
finally {
    if ($gameLock) { $gameLock.Dispose() }
    if ($maintenanceLock) { $maintenanceLock.Dispose() }
    if ($stage -and (Test-Path -LiteralPath $stage)) { Remove-Item -LiteralPath $stage -Recurse -Force -ErrorAction SilentlyContinue }
    if ($temp -and (Test-Path -LiteralPath $temp)) { Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue }
}
