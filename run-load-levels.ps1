$ErrorActionPreference = 'Stop'

$baseUrl = 'http://127.0.0.1:8000'
$locust = Join-Path (Get-Location) '.venv\Scripts\locust.exe'
$health = Invoke-WebRequest -Uri "$baseUrl/items" -TimeoutSec 3
$healthBody = $health.Content | ConvertFrom-Json
if ($health.StatusCode -ne 200 -or $healthBody.path -ne '/items' -or -not $healthBody.ok) {
    throw 'The expected SIS 4 local target is not responding on 127.0.0.1:8000. Start target.py first.'
}
if (-not (Test-Path $locust)) {
    throw 'Locust is not installed in .venv; follow the setup commands in REPORT.md.'
}

New-Item -ItemType Directory -Force .\results | Out-Null

$levels = @(
    @{ Users = 20;  SpawnRate = 5;  RunSeconds = 60 }
    @{ Users = 50;  SpawnRate = 10; RunSeconds = 60 }
    # Five seconds to ramp to 80 users, then 60 seconds at the target load.
    @{ Users = 80;  SpawnRate = 16; RunSeconds = 65 }
    @{ Users = 100; SpawnRate = 20; RunSeconds = 60 }
    @{ Users = 150; SpawnRate = 25; RunSeconds = 60 }
    @{ Users = 200; SpawnRate = 50; RunSeconds = 60 }
)

foreach ($level in $levels) {
    $prefix = ".\results\users-$($level.Users)"
    Write-Host "Starting local Locust run: $($level.Users) users, $($level.RunSeconds) seconds total" -ForegroundColor Cyan
    & $locust -f .\locustfile.py --headless `
        --users $level.Users `
        --spawn-rate $level.SpawnRate `
        --run-time "$($level.RunSeconds)s" `
        --csv $prefix `
        --csv-full-history

    if ($LASTEXITCODE -ne 0) {
        throw "Locust failed at the $($level.Users)-user load level (exit code $LASTEXITCODE)."
    }
}

Write-Host 'All six local runs finished. CSV files are in .\results.' -ForegroundColor Green
