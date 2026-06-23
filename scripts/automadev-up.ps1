param(
    [switch]$OpenBrowser,
    [switch]$SkipBuild,
    [int]$TimeoutSeconds = 240
)

$ErrorActionPreference = "Stop"
$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
$EnvFile = Join-Path $Root ".env"
$EnvExample = Join-Path $Root ".env.example"
$GeneratedDir = Join-Path $Root "generated\setup"
$StatusFile = Join-Path $GeneratedDir "status.json"

function Write-Step {
    param([string]$Message)
    Write-Host ""
    Write-Host "==> $Message" -ForegroundColor Cyan
}

function Test-CommandExists {
    param([string]$Name)
    return [bool](Get-Command $Name -ErrorAction SilentlyContinue)
}

function Wait-HttpReady {
    param(
        [string]$Name,
        [string]$Url,
        [int]$Timeout
    )

    $Started = Get-Date
    do {
        try {
            $Response = Invoke-WebRequest -UseBasicParsing -Uri $Url -TimeoutSec 5
            if ($Response.StatusCode -ge 200 -and $Response.StatusCode -lt 500) {
                Write-Host "READY  $Name -> $Url" -ForegroundColor Green
                return $true
            }
        } catch {
            Start-Sleep -Seconds 3
        }
    } while (((Get-Date) - $Started).TotalSeconds -lt $Timeout)

    Write-Host "WAIT   $Name did not become ready before timeout -> $Url" -ForegroundColor Yellow
    return $false
}

Set-Location $Root
New-Item -ItemType Directory -Force -Path $GeneratedDir | Out-Null

Write-Step "Automadev one-button preflight"

if (-not (Test-CommandExists "docker")) {
    throw "Docker was not found. Install Docker Desktop, start it, then run START-AUTOMADEV.bat again."
}

try {
    docker info *> $null
} catch {
    throw "Docker is installed but not running. Start Docker Desktop, then run START-AUTOMADEV.bat again."
}

if (-not (Test-Path $EnvFile)) {
    Copy-Item $EnvExample $EnvFile
    Write-Host "Created .env from .env.example"
}

Write-Step "Starting Automadev platform"

if ($SkipBuild) {
    docker compose up -d
} else {
    docker compose up --build -d
}

Write-Step "Waiting for services"

$Checks = @(
    @{ name = "Developer Portal"; url = "http://localhost:3000" },
    @{ name = "Automadev API"; url = "http://localhost:8000/healthz" },
    @{ name = "Prometheus"; url = "http://localhost:9090/-/ready" },
    @{ name = "Grafana"; url = "http://localhost:3001/api/health" },
    @{ name = "Loki"; url = "http://localhost:3100/ready" }
)

$Ready = 0
foreach ($Check in $Checks) {
    if (Wait-HttpReady -Name $Check.name -Url $Check.url -Timeout $TimeoutSeconds) {
        $Ready += 1
    }
}

$Score = [math]::Round(($Ready / $Checks.Count) * 100, 2)
$Status = @{
    generated_at = (Get-Date).ToString("o")
    ready_services = $Ready
    total_services = $Checks.Count
    readiness_score = $Score
    urls = @{
        portal = "http://localhost:3000"
        api_docs = "http://localhost:8000/docs"
        grafana = "http://localhost:3001"
        prometheus = "http://localhost:9090"
        loki = "http://localhost:3100"
    }
}

$Status | ConvertTo-Json -Depth 5 | Set-Content -Path $StatusFile -Encoding UTF8

Write-Step "Automadev readiness report"
Write-Host "Readiness score: $Score% ($Ready/$($Checks.Count) services ready)"
Write-Host "Portal:     http://localhost:3000"
Write-Host "API docs:   http://localhost:8000/docs"
Write-Host "Grafana:    http://localhost:3001"
Write-Host "Prometheus: http://localhost:9090"
Write-Host "Loki:       http://localhost:3100"
Write-Host "Status:     $StatusFile"

if ($OpenBrowser) {
    Start-Process "http://localhost:3000"
}
