$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '..\tools\github-download.ps1')

class RwfTestDownloadException : System.Exception {
    [object]$Response
    RwfTestDownloadException() : base('Not found') {
        $this.Response = [pscustomobject]@{StatusCode = 404}
    }
}

$script:requests = 0
$script:logins = 0
$script:publicRepo = $false
$script:denyAll = $false

function Get-GitHubAccessToken([string]$InstallDirectory) {
    $script:logins++
    return 'test-access'
}

function Invoke-WebRequest {
    param([switch]$UseBasicParsing, $Uri, $Headers, $OutFile, $TimeoutSec)
    $script:requests++
    if ($script:publicRepo) { return }
    if ($script:denyAll -or -not $Headers.Authorization) { throw [RwfTestDownloadException]::new() }
    if ($Headers.Authorization -ne 'Bearer test-access') { throw 'Credencial incorreta' }
}

Download-GitHubSource 'example/private' 'main' 'unused.zip' 'unused-install'
if ($script:requests -ne 2 -or $script:logins -ne 1) { throw 'Nao autenticou apos recusa de acesso anonimo' }

$script:publicRepo = $true
Download-GitHubSource 'example/public' 'main' 'unused.zip' 'unused-install'
if ($script:requests -ne 3 -or $script:logins -ne 1) { throw 'Pediu login para repositorio publico' }

$script:publicRepo = $false
$script:denyAll = $true
$failed = $false
try { Download-GitHubSource 'example/forbidden' 'main' 'unused.zip' 'unused-install' }
catch {
    $failed = $true
    if ($_.Exception.Message -match 'test-access') { throw 'Credencial exposta no erro' }
}
if (-not $failed) { throw 'Nao rejeitou conta sem acesso' }
Write-Host 'Testes de download privado/publico e conta sem acesso passaram.'
