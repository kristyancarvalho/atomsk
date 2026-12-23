#!/usr/bin/env python3
import subprocess, sys, time


def run(args):
    try:
        return subprocess.run(args, text=True, capture_output=True, timeout=12)
    except (OSError, subprocess.SubprocessError):
        return None


def succeeded(result):
    return result is not None and result.returncode == 0


def power(value):
    if value == 'on':
        run(['rfkill', 'unblock', 'bluetooth'])
        for attempt in range(4):
            if succeeded(run(['bluetoothctl', 'power', 'on'])):
                return 0
            time.sleep(0.4)
        return 1
    return 0 if succeeded(run(['bluetoothctl', 'power', value])) else 1


if len(sys.argv) < 3:
    raise SystemExit('usage: bluetooth.py {power|connect|disconnect} value')
if sys.argv[1] == 'power':
    raise SystemExit(power(sys.argv[2]))
if sys.argv[1] in ('connect', 'disconnect'):
    raise SystemExit(0 if succeeded(run(['bluetoothctl', sys.argv[1], sys.argv[2]])) else 1)
raise SystemExit('usage: bluetooth.py {power|connect|disconnect} value')
