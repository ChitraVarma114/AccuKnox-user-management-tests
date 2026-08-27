#!/usr/bin/env python3
"""
Application Health Checker
--------------------------
Checks whether an application is UP or DOWN by inspecting the HTTP status
code returned by a GET request to its URL.

  - UP   : the server responds with a 2xx or 3xx status code.
  - DOWN : any 4xx/5xx status code, a timeout, or a connection error.

Each check is timestamped and written to the console and a log file.

Usage:
    python app_health_checker.py https://example.com
    python app_health_checker.py https://example.com --interval 30
    python app_health_checker.py https://example.com --once

Requires:
    pip install requests
"""

import argparse
import logging
import sys
import time
from datetime import datetime

try:
    import requests
except ImportError:
    sys.exit(
        "requests is not installed. Run:  pip install requests"
    )

LOG_FILE = "app_health.log"

logger = logging.getLogger("app_health")
logger.setLevel(logging.INFO)

_file_handler = logging.FileHandler(LOG_FILE)
_file_handler.setFormatter(logging.Formatter("%(asctime)s  %(message)s"))
logger.addHandler(_file_handler)

_console_handler = logging.StreamHandler(sys.stdout)
_console_handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(_console_handler)


def check_once(url, timeout):
    """
    Perform a single health check.
    Returns a tuple: (is_up: bool, detail: str)
    """
    try:
        # allow_redirects=True so a 301/302 to a healthy page still counts as UP.
        response = requests.get(url, timeout=timeout)
        code = response.status_code
        if 200 <= code < 400:
            return True, f"status {code}"
        return False, f"status {code}"
    except requests.exceptions.Timeout:
        return False, f"timed out after {timeout}s"
    except requests.exceptions.ConnectionError:
        return False, "connection error"
    except requests.exceptions.RequestException as exc:
        # Catch-all for any other requests error so the script never crashes.
        return False, f"request error: {exc}"


def run_check(url, timeout):
    is_up, detail = check_once(url, timeout)
    verdict = "UP" if is_up else "DOWN"
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logger.info(f"[{stamp}]  {url}  ->  {verdict}  ({detail})")
    return is_up


def main():
    parser = argparse.ArgumentParser(description="Application HTTP health checker.")
    parser.add_argument("url", help="URL of the application to check")
    parser.add_argument("--timeout", type=float, default=5.0,
                        help="Request timeout in seconds (default 5)")
    parser.add_argument("--interval", type=int, default=30,
                        help="Seconds between checks in continuous mode")
    parser.add_argument("--once", action="store_true",
                        help="Run a single check and exit")
    args = parser.parse_args()

    logger.info(f"Application health checker started for {args.url}. "
                f"Logging to '{LOG_FILE}'.")

    try:
        if args.once:
            up = run_check(args.url, args.timeout)
            # Exit code 0 if UP, 1 if DOWN — useful for CI / cron.
            sys.exit(0 if up else 1)
        else:
            while True:
                run_check(args.url, args.timeout)
                time.sleep(args.interval)
    except KeyboardInterrupt:
        logger.info("Health checker stopped by user.")


if __name__ == "__main__":
    main()
