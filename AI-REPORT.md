# SIS 4 — AI use disclosure

## Tool and model

- **Tool:** OpenAI Codex coding assistant.
- **Model:** GPT-6.
- **Date:** 2026-12-05.
- **Use:** Scaffold the local HTTP target, Locust load test script, pre-run Little's Law capacity calculations, headless test runner, and `REPORT.md` template. No load tests were run against external or public systems; all executions were restricted to `127.0.0.1:8000`.

## Prompt

I attached the Week 12 performance testing handout and SIS 4 specification, set the workspace to `C:\Users\ASUS\Desktop\SOFTWARE\sis4`, and submitted the following prompt:

> “Using the Week 12 performance testing handout and SIS 4 requirements, scaffold the test suite and report template in `C:\Users\ASUS\Desktop\SOFTWARE\sis4`:
> 1. Modify the baseline `target.py` (bound strictly to `127.0.0.1:8000`) with a concrete worker count and per-request service time change, and explain the resulting capacity adjustment.
> 2. Create `locustfile.py` implementing a 7:3 weighted task mix (`GET /items` vs. `GET /items/42`, grouped as `GET /items/[id]`) with a `0.5–1.5 s` think time targeting `127.0.0.1:8000`.
> 3. Compute the theoretical server capacity, single-user request rate, and saturation knee using Little's Law prior to running any load tests.
> 4. Generate a PowerShell script (`run-load-levels.ps1`) to run headless Locust tests across the handout load steps and export CSV metrics.
> 5. Create a structured `REPORT.md` template covering all seven SIS 4 deliverable sections, leaving empirical results and post-run analysis blank until local runs complete.”

## AI output and changes made

### Raw pre-run output

> The modified target has a theoretical capacity of `6 / 0.08 = 75 requests/s`. With a mean one-second think time and about 0.08 seconds of service time, one virtual user should produce about `1 / 1.08 = 0.926 requests/s`, giving a predicted knee near `75 / 0.926 = 81 users`.

### Generated artifacts and manual edits

The initial generated code and baseline prediction are preserved in `target.py`, `locustfile.py`, `run-load-levels.ps1`, and the pre-run prediction section of `REPORT.md`:

- **Local target (`target.py`):** Generated with `WORKERS = 6` and `WORK_SECONDS = 0.08` (changed from the handout baseline of `5` workers and `0.05` s), yielding a theoretical capacity of `75 req/s` on `127.0.0.1:8000`. Manually refined to gracefully handle client socket disconnects and connection resets when timed Locust runs terminate.
- **Locust workload (`locustfile.py`):** Generated with a `7:3` task ratio between `GET /items` and `GET /items/42` (grouped as `GET /items/[id]`) and a `0.5–1.5 s` (`1.0 s` mean) think time, targeting `127.0.0.1:8000`.
- **Pre-run prediction (`REPORT.md`):** Recorded prior to executing any load tests (`~0.926 req/s` per virtual user and an estimated saturation knee near `81` concurrent users), followed by manual post-run analysis explaining the gap between theoretical capacity and measured throughput/latency.
- **Run script & measurements (`run-load-levels.ps1`, `results/*.csv`):** Generated to automate 60-second headless Locust runs and export CSV statistics. Manually updated to include an `80`-user acceptance level (running for `65 s` total: ~5 s ramp-up plus 60 s sustained at 80 users) alongside the five standard handout steps so the stated six-part performance requirement is measured directly. All final table metrics (`throughput`, `p50`, `p95`, `p99`, error rate) were extracted directly from the `Aggregated` row of each run's `*_stats.csv` file without averaging percentiles across runs or fabricating values.