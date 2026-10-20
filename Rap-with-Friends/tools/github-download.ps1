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
