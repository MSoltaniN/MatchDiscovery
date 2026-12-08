param([Parameter(Mandatory=$true)][string]$Python)
$ErrorActionPreference = "Stop"
# pip retains installed versions that satisfy requirements; no --upgrade or --force-reinstall.
& $Python -m pip install --disable-pip-version-check -r backend/requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Python dependency installation failed: $LASTEXITCODE" }
& $Python -m pip check
if ($LASTEXITCODE -ne 0) { throw "Python dependency validation failed: $LASTEXITCODE" }
Push-Location frontend
try {
    $inputs = @("package.json")
    if (Test-Path "package-lock.json") { $inputs += "package-lock.json" }
    $fingerprint = ($inputs | ForEach-Object { (Get-FileHash $_ -Algorithm SHA256).Hash }) -join ":"
    $stamp = "node_modules/.match-dependencies"
    $previous = if (Test-Path $stamp) { (Get-Content $stamp -Raw).Trim() } else { "" }
    if ($previous -ne $fingerprint -or !(Test-Path "node_modules/.bin/vite.cmd")) {
        npm.cmd install --no-audit --no-fund
        if ($LASTEXITCODE -ne 0) { throw "Frontend dependency installation failed: $LASTEXITCODE" }
        $inputs = @("package.json")
        if (Test-Path "package-lock.json") { $inputs += "package-lock.json" }
        $fingerprint = ($inputs | ForEach-Object { (Get-FileHash $_ -Algorithm SHA256).Hash }) -join ":"
        Set-Content -Path $stamp -Value $fingerprint
    } else {
        Write-Host "Frontend dependencies unchanged."
    }
} finally { Pop-Location }
