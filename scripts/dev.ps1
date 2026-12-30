# Start (or detect) the NeuralGraph API on the contract base URL.
# All server output is appended to logs/api.log.
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$LogsDir = Join-Path $Root 'logs'
New-Item -ItemType Directory -Force -Path $LogsDir | Out-Null
Set-Location $Root
$BaseUrl = if ($env:API_BASE_URL) { $env:API_BASE_URL.TrimEnd('/') } else { 'http://localhost:8080' }
$ApiLog = Join-Path $LogsDir 'api.log'

try {
    $null = Invoke-WebRequest -Uri "$BaseUrl/api/graph" -UseBasicParsing -TimeoutSec 2
    Write-Host "API already responding at $BaseUrl (log: $ApiLog)"
    exit 0
} catch {
    # Not running; start it below.
}

if (-not $env:NEURALGRAPH_API_ADDR) { $env:NEURALGRAPH_API_ADDR = '0.0.0.0:8080' }
Add-Content -Path $ApiLog -Value "=== $(Get-Date -Format o) starting NeuralGraph API for $BaseUrl ==="
cargo run -p neuralgraph-api 2>&1 | Tee-Object -FilePath $ApiLog -Append
