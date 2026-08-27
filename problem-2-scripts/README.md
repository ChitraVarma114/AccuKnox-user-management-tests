# Problem Statement 2 — Scripting

Two of the four scripting objectives, implemented in Python:

1. **System Health Monitoring Script** (`system_health_monitor.py`)
2. **Application Health Checker** (`app_health_checker.py`)

## Setup

```bash
pip install -r requirements.txt
```

## 1. System Health Monitor

Monitors CPU, memory, and disk usage plus top processes. Logs an **ALERT**
to the console and `system_health.log` whenever a metric exceeds its threshold.

```bash
# Single check with default thresholds (80% each)
python system_health_monitor.py --once

# Custom thresholds
python system_health_monitor.py --cpu 90 --mem 75 --disk 85 --once

# Continuous monitoring every 10 seconds (Ctrl+C to stop)
python system_health_monitor.py --interval 10
```

Options: `--cpu`, `--mem`, `--disk` (percent thresholds), `--interval`
(seconds between checks), `--once` (run one check and exit).

## 2. Application Health Checker

Checks an application's HTTP status. Reports **UP** for 2xx/3xx responses and
**DOWN** for 4xx/5xx, timeouts, or connection errors. Logs each check to the
console and `app_health.log`.

```bash
# Single check (exit code 0 if UP, 1 if DOWN — handy for CI/cron)
python app_health_checker.py https://example.com --once

# Continuous monitoring every 30 seconds
python app_health_checker.py https://example.com --interval 30
```

Options: `--timeout` (request timeout in seconds), `--interval`
(seconds between checks), `--once` (run one check and exit).

## Notes

- Both scripts fail gracefully: missing dependencies print an install hint
  instead of a traceback, and the health checker catches timeouts and
  connection errors rather than crashing.
- Tested on Python 3.10.
