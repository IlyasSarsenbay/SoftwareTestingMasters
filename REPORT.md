# SIS 4 — Local performance test

## Scope and safety

This exercise sends traffic only to the small server in `target.py`, bound to `127.0.0.1:8000`. It does not send load to Toolshop or any public service.

## Target and change

The target is a stateless JSON HTTP server. I changed the handout baseline from 5 workers processing requests for 0.05 seconds to **6 workers processing requests for 0.08 seconds**. The gate is a semaphore, so only six requests can be processed at once. The theoretical service capacity is `6 / 0.08 = 75 requests/s`. The response body is generated per request; there is no database or persistent test dataset.

## Workload model

- 70% `GET /items` and 30% `GET /items/42`, using Locust task weights 7:3.
- Each virtual user waits a random 0.5–1.5 seconds between requests (mean think time: 1.0 second).
- Load levels: 20, 50, 80, 100, 150, and 200 users, with the spawn rates shown in `run-load-levels.ps1`. The 80-user run directly checks the stated performance requirement.
- Each regular level runs for 60 seconds. The 80-user acceptance run lasts 65 seconds total: about 5 seconds to ramp up, then 60 seconds at 80 users. Results are saved as per-level CSV files under `results/`.
- The mix is an assumed practice workload; no real usage analytics are available.

## Performance requirement

With **80 concurrent users** using the 70:30 list/detail mix, p95 response time should stay below **250 ms**, p99 below **500 ms**, and the error rate below **1%**, sustained for **60 seconds**, against the local Windows development machine. The target is stateless and uses no persistent data volume; responses average about 31 bytes.

## Prediction (written before the load run)

- Theoretical target capacity: **75 requests/s** (`6 workers / 0.08 s`).
- At low load, one virtual user should produce about **0.926 requests/s**: `1 / (1.0 s mean think time + 0.08 s service time)`.
- The predicted knee is about **81 users**: `75 / 0.926`. Throughput should rise roughly with users up to around this point, then flatten near the target capacity while p95/p99 latency grows.
- The measured maximum may be slightly below 75 requests/s because of HTTP handling, thread scheduling, JSON work, and the load generator sharing the same machine.

## Environment

- Test date: 2026-12-05.
- OS: Windows, kernel/build `10.0.26300`.
- CPU: AMD Ryzen 7 6800HS with Radeon Graphics (16 logical CPUs).
- RAM: 15.2 GiB visible to the test process.
- Python: 3.13.9.
- Locust: 2.48.0.
- Target data volume: stateless; no database and no stored records.

## Results

Values below are from the `Aggregated` row of each generated Locust `*_stats.csv`. Percentiles are not averaged across levels.

| Users | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Error rate |
|---:|---:|---:|---:|---:|---:|
| 20 | 18.09 | 82 | 83 | 85 | 0% |
| 50 | 44.73 | 82 | 110 | 160 | 0% |
| 80 | 69.27 | 120 | 200 | 270 | 0% |
| 100 | 72.79 | 330 | 420 | 520 | 0% |
| 150 | 73.17 | 1,000 | 1,100 | 1,200 | 0% |
| 200 | 74.07 | 1,700 | 1,800 | 1,800 | 0% |

## Analysis and conclusion

The regular levels ran for 60 seconds. The final 80-user acceptance run lasted 65 seconds total to allow about 5 seconds to spawn users and then sustain the full 80-user load for 60 seconds. The earlier 60-second exploratory 80-user result was replaced by this run. The target and load generator shared the same PC.

- **Observed knee:** between 80 and 100 users. Throughput rises from 69.27 req/s at 80 to 72.79 req/s at 100, then nearly levels off at 73.17–74.07 req/s through 200 users. Latency grows sharply above the knee.
- **Prediction:** the predicted knee was about 81 users, close to the measured transition between 80 and 100.
- **Capacity gap:** measured maximum throughput was 74.07 req/s versus the theoretical 75 req/s (about 1.2% lower). HTTP handling, thread scheduling, JSON serialization, and Locust sharing the same PC account for the small difference.
- **Requirement at 80 users:** passed in this run: p95 200 ms < 250 ms, p99 270 ms < 500 ms, and 0% failures < 1% for 60 seconds at the full load.
- **Next investigation:** increase the target worker count while keeping the same workload, then compare whether the knee moves proportionally.

This is one run per level, not a repeatability study; repeat the levels before treating these numbers as a stable capacity guarantee.

## Reproduce

The dependency is pinned in `requirements.txt`. On a machine with Python 3.10+ and pip, use this standard setup from the `sis4` directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On the test PC used for this report, Python was not installed globally, so Python 3.13.9 was managed locally with `uv` instead:

```powershell
$env:UV_PYTHON_INSTALL_DIR = Join-Path (Get-Location) '.uv\python'
$env:UV_CACHE_DIR = Join-Path (Get-Location) '.uv\cache'
uv python install 3.13
$pythonPath = Join-Path (Get-Location) '.uv\python\cpython-3.13.9-windows-x86_64-none\python.exe'
uv venv --python $pythonPath .venv
uv pip install --python .\.venv\Scripts\python.exe -r .\requirements.txt
```

Start the local target in one PowerShell window:

```powershell
& .\.venv\Scripts\python.exe .\target.py
```

In a second PowerShell window, run the six local load levels:

```powershell
Set-Location .\sis4
.\run-load-levels.ps1
```

The script checks that the expected target is available at `127.0.0.1:8000`, then runs the five regular levels for 60 seconds each and the 80-user acceptance level for 65 seconds total (ramp-up plus 60 seconds sustained). Stop the target with Ctrl+C when the runs finish.
