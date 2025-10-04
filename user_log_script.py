"""User log script

Creates or appends a log file with username, timestamp, and system uptime info.

Usage example:
    python user_log_script.py --user Zara --filename mylog.txt

This script demonstrates argparse, subprocess, datetime, os, and file I/O
with basic error handling.
"""
from __future__ import annotations

import argparse
import datetime
import os
import platform
import subprocess
import sys


def get_uptime() -> str:
    """Return system uptime or systeminfo output depending on platform.

    Uses subprocess to run the appropriate command. Catches errors and
    returns a helpful message on failure.
    """
    system = platform.system()
    # Choose command based on OS
    if system == "Windows":
        cmd = ["systeminfo"]
    else:
        # Most Linux/macOS provide 'uptime'
        cmd = ["uptime"]

    try:
        # Run the command, capture output as text
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if result.returncode == 0:
            return result.stdout.strip()
        # Non-zero exit code: include stderr if available
        stderr = result.stderr.strip() if result.stderr else ""
        return f"Command returned code {result.returncode}. {stderr}"
    except FileNotFoundError:
        # Command not found on the PATH
        return f"Command not found: {cmd[0]}"
    except Exception as exc:  # pragma: no cover - defensive fallback
        # Any unexpected error from subprocess
        return f"Failed to get uptime info: {exc}"


def write_log(filename: str, username: str, timestamp: str, uptime_info: str) -> None:
    """Append a structured log entry to the given filename.

    Uses a try/except to catch file I/O errors and re-raise them to the caller.
    """
    # Build the log text using string formatting
    separator = "=" * 60
    log_entry = (
        f"{separator}\n"
        f"User: {username}\n"
        f"Timestamp: {timestamp}\n"
        f"Uptime/System Info:\n{uptime_info}\n"
        f"{separator}\n\n"
    )

    # Write (append) to the file
    with open(filename, "a", encoding="utf-8") as f:
        f.write(log_entry)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse and return command-line arguments."""
    parser = argparse.ArgumentParser(description="Create or append a user system log file.")
    parser.add_argument("--user", required=True, help="Username to include in the log")
    parser.add_argument(
        "--filename",
        required=True,
        help="Name of the log file to create or append to (relative or absolute)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Main entry point. Returns an exit code (0 on success, non-zero on failure)."""
    args = parse_args(argv)
    username = args.user
    filename = args.filename

    # Get current date/time
    now = datetime.datetime.now()
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")

    # Retrieve uptime / systeminfo output
    try:
        uptime_info = get_uptime()
    except Exception as exc:  # defensive: get_uptime should return a string
        uptime_info = f"Failed to get uptime: {exc}"

    # Try to write the log and handle file errors gracefully
    try:
        write_log(filename, username, timestamp, uptime_info)
    except Exception as exc:
        # Print a failure message with the exception and return non-zero
        print(f"Failed to write log file '{filename}': {exc}")
        return 2

    # On success, print the full path and success message
    try:
        full_path = os.path.abspath(filename)
        cwd = os.getcwd()
        print(f"Log saved successfully for user {username}!")
        print(f"Saved file: {full_path}")
        print(f"Current working directory: {cwd}")
    except Exception:  # pragma: no cover - extremely unlikely
        print(f"Log saved successfully for user {username}!")

    return 0


if __name__ == "__main__":
    # Use sys.exit to propagate the exit code to the shell
    raise SystemExit(main())
