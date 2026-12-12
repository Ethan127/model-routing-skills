#!/usr/bin/env python3
"""Claude Code statusLine command that records Claude Pro rate limits for check_usage.py.

NOT NEEDED INSIDE OMNIGENT: Omnigent installs its own statusLine in every Claude Code session and
check_usage.py reads that capture directly (and Omnigent's --settings would override this one anyway).
Only use this for standalone Claude Code outside Omnigent.

Claude Code pipes a JSON object to the statusLine command on every refresh; on subscription
plans it includes `rate_limits` with a 5-hour and a 7-day window (`used_percentage`,
`resets_at`). This script saves them to ~/.cache/model-router/claude-rate-limits.json
(override the directory with MODEL_ROUTER_CACHE) and prints a short status line.

Install (only with the user's OK; it changes ~/.claude/settings.json):
  "statusLine": {"type": "command", "command": "python3 /ABS/PATH/claude_statusline_tap.py"}
If a statusLine already exists, chain it instead: set MODEL_ROUTER_CHAIN to the old command and
this script will run it with the same input and print its output.
"""
import json
import os
import pathlib
import subprocess
import sys
import time


def pct_and_reset(win):
    if not isinstance(win, dict):
        return None, None
    used = win.get("used_percentage", win.get("used_percent", win.get("utilization")))
    reset = win.get("resets_at", win.get("reset_at"))
    if isinstance(reset, str):
        try:
            import datetime as dt
            reset = dt.datetime.fromisoformat(reset.replace("Z", "+00:00")).timestamp()
        except ValueError:
            reset = None
    return used, reset


def main():
    raw = sys.stdin.read()
    try:
        data = json.loads(raw or "{}")
    except ValueError:
        data = {}
    rl = data.get("rate_limits") or {}
    five = week = None
    for key, win in (rl.items() if isinstance(rl, dict) else []):
        k = key.lower()
        if "five" in k or "5h" in k or "5_hour" in k:
            five = win
        elif "seven" in k or "7d" in k or "week" in k:
            week = win
    f, fr = pct_and_reset(five)
    w, wr = pct_and_reset(week)
    if f is not None or w is not None:
        cache = pathlib.Path(os.environ.get("MODEL_ROUTER_CACHE", "~/.cache/model-router")).expanduser()
        cache.mkdir(parents=True, exist_ok=True)
        tmp = cache / "claude-rate-limits.json.tmp"
        tmp.write_text(json.dumps({"five_hour_pct": f, "five_hour_resets_at": fr, "weekly_pct": w,
                                   "weekly_resets_at": wr, "written_at": time.time()}))
        tmp.replace(cache / "claude-rate-limits.json")
    chain = os.environ.get("MODEL_ROUTER_CHAIN")
    if chain:
        out = subprocess.run(chain, shell=True, input=raw, capture_output=True, text=True).stdout.strip()
        print(out)
        return
    model = (data.get("model") or {}).get("display_name", "")
    parts = [model] if model else []
    if f is not None:
        parts.append(f"5h {round(f)}%")
    if w is not None:
        parts.append(f"wk {round(w)}%")
    print(" · ".join(parts))


if __name__ == "__main__":
    main()
