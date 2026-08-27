#!/usr/bin/env python3
"""
System Health Monitoring Script
--------------------------------
Monitors CPU, memory, and disk usage plus the top resource-consuming
processes. When any metric exceeds its configured threshold, an ALERT
line is written both to the console and to a log file.

Usage:
    python system_health_monitor.py
    python system_health_monitor.py --cpu 90 --mem 75 --disk 85 --once

Requires:
    pip install psutil
"""

import argparse
import logging
import sys
import time
from datetime import datetime

try:
    import psutil
except ImportError:
    sys.exit(
        "psutil is not installed. Run:  pip install psutil"
    )

LOG_FILE = "system_health.log"

# ---------------------------------------------------------------------------
# Logging setup: write to both a file and the console.
# ---------------------------------------------------------------------------
logger = logging.getLogger("system_health")
logger.setLevel(logging.INFO)

_file_handler = logging.FileHandler(LOG_FILE)
_file_handler.setFormatter(logging.Formatter("%(asctime)s  %(message)s"))
logger.addHandler(_file_handler)

_console_handler = logging.StreamHandler(sys.stdout)
_console_handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(_console_handler)


def top_processes(limit=5):
    """Return the top `limit` processes by CPU usage as a readable string."""
    procs = []
    for proc in psutil.process_iter(["pid", "name", "cpu_percent"]):
        try:
            procs.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            # Process ended or we lack permission — skip it, don't crash.
            continue
    procs.sort(key=lambda p: (p.get("cpu_percent") or 0), reverse=True)
    lines = []
    for p in procs[:limit]:
        lines.append(
            f"    PID {p['pid']:>6}  {(p['name'] or 'unknown')[:25]:<25}  "
            f"CPU {p.get('cpu_percent') or 0:.1f}%"
        )
    return "\n".join(lines) if lines else "    (no process data available)"


def check_health(cpu_threshold, mem_threshold, disk_threshold):
    """Take one health reading and log any threshold breaches."""
    # cpu_percent with interval=1 gives an accurate reading over one second.
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage("/").percent

    logger.info("-" * 60)
    logger.info(f"Health check at {datetime.now():%Y-%m-%d %H:%M:%S}")
    logger.info(f"  CPU usage    : {cpu:.1f}%  (threshold {cpu_threshold}%)")
    logger.info(f"  Memory usage : {mem:.1f}%  (threshold {mem_threshold}%)")
    logger.info(f"  Disk usage   : {disk:.1f}%  (threshold {disk_threshold}%)")

    alerts = []
    if cpu > cpu_threshold:
        alerts.append(f"CPU usage {cpu:.1f}% exceeds {cpu_threshold}%")
    if mem > mem_threshold:
        alerts.append(f"Memory usage {mem:.1f}% exceeds {mem_threshold}%")
    if disk > disk_threshold:
        alerts.append(f"Disk usage {disk:.1f}% exceeds {disk_threshold}%")

    if alerts:
        for a in alerts:
            logger.info(f"  ALERT: {a}")
        logger.info("  Top processes by CPU:")
        logger.info(top_processes())
    else:
        logger.info("  Status: OK — all metrics within thresholds.")

    return bool(alerts)


def main():
    parser = argparse.ArgumentParser(description="Simple system health monitor.")
    parser.add_argument("--cpu", type=float, default=80.0, help="CPU%% alert threshold")
    parser.add_argument("--mem", type=float, default=80.0, help="Memory%% alert threshold")
    parser.add_argument("--disk", type=float, default=80.0, help="Disk%% alert threshold")
    parser.add_argument("--interval", type=int, default=10,
                        help="Seconds between checks in continuous mode")
    parser.add_argument("--once", action="store_true",
                        help="Run a single check and exit")
    args = parser.parse_args()

    logger.info(f"System health monitor started. Logging to '{LOG_FILE}'.")

    # Prime cpu_percent so the first per-process reading isn't all zeros.
    psutil.cpu_percent(interval=None)

    try:
        if args.once:
            check_health(args.cpu, args.mem, args.disk)
        else:
            while True:
                check_health(args.cpu, args.mem, args.disk)
                time.sleep(args.interval)
    except KeyboardInterrupt:
        logger.info("Monitor stopped by user.")


if __name__ == "__main__":
    main()
