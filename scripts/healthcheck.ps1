param(
    [int]$TimeoutSeconds = 5
)

$ErrorActionPreference = "Stop"
$Checks = @(
    @{ name = "Developer Portal"; url = "http://localhost:3000" },
    @{ name = "Automadev API"; url = "http://localhost:8000/healthz" },
    @{ name = "Prometheus"; url = "http://localhost:9090/-/ready" },
    @{ name = "Grafana"; url = "http://localhost:3001/api/health" },
    @{ name = "Loki"; url = "http://localhost:3100/ready" }
)

$Ready = 0
foreach ($Check in $Checks) {
    try {
        $Response = Invoke-WebRequest -UseBasicParsing -Uri $Check.url -TimeoutSec $TimeoutSeconds
        if ($Response.StatusCode -ge 200 -and $Response.StatusCode -lt 500) {
            $Ready += 1
            Write-Host "READY  $($Check.name)" -ForegroundColor Green
        }
    } catch {
        Write-Host "DOWN   $($Check.name)" -ForegroundColor Yellow
    }
}

$Score = [math]::Round(($Ready / $Checks.Count) * 100, 2)
Write-Host "Readiness score: $Score% ($Ready/$($Checks.Count))"

if ($Ready -ne $Checks.Count) {
    exit 1
}
