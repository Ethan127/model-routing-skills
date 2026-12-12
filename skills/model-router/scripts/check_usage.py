#!/usr/bin/env python3
"""Report how much of each subscription quota pool is used, and whether to hand off.

Pools and where the numbers come from (all read-only):
  codex       ChatGPT Plus / Codex: newest `rate_limits` event in Codex rollout logs
              (~/.codex/sessions and ~/.omnigent/codex-native/*/codex-home/sessions).
  gemini      Google AI Pro, Gemini models in Antigravity: `agy usage`.
  ag-claude   Google AI Pro, "Claude and GPT models" meter in Antigravity: `agy usage`.
  claude      Claude Pro: Omnigent's own statusLine capture for Claude Code sessions
              (<tmp>/omnigent-*/claude-native/<session>/context_raw.json, field `rate_limits`),
              newest file wins. Outside Omnigent: the cache written by claude_statusline_tap.py
              (~/.cache/model-router/claude-rate-limits.json). "unknown" if neither exists.

Verdict per pool, from the worse of the 5-hour and weekly windows:
  ok        below the warn thresholds
  warn      5h >= 75% or weekly >= 85%: send new non-critical work to another pool
  handoff   5h >= 90% or weekly >= 95%: checkpoint now and hand off to another vendor
  unknown   no data (treat as `warn` for anything that would take > 30 minutes)

Usage:
  check_usage.py                 table for all pools
  check_usage.py --json          JSON for all pools
  check_usage.py --pool codex    one line; exit code 0 ok, 10 warn/unknown, 20 handoff
"""
import argparse
import datetime as dt
import glob
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time

WARN_5H, HANDOFF_5H = 75.0, 90.0
WARN_WK, HANDOFF_WK = 85.0, 95.0
CLAUDE_CACHE = pathlib.Path(os.environ.get("MODEL_ROUTER_CACHE", "~/.cache/model-router")).expanduser() / "claude-rate-limits.json"
NOW = time.time()


def window(used, resets_at):
    """A window dict; a window whose reset time has passed is reported as 0% used."""
    if used is None:
        return None
    if resets_at is not None and resets_at < NOW:
        used = 0.0
    return {"used_pct": round(float(used), 1), "resets_at": resets_at,
            "resets_in_min": None if resets_at is None else max(0, round((resets_at - NOW) / 60))}


def verdict(five, week):
    if five is None and week is None:
        return "unknown"
    f = five["used_pct"] if five else 0
    w = week["used_pct"] if week else 0
    if f >= HANDOFF_5H or w >= HANDOFF_WK:
        return "handoff"
    if f >= WARN_5H or w >= WARN_WK:
        return "warn"
    return "ok"


def read_lines(path):
    if path.endswith(".zst"):
        try:
            out = subprocess.run(["zstd", "-dc", path], capture_output=True, text=True, timeout=30).stdout
        except (OSError, subprocess.TimeoutExpired):
            return []
        return out.splitlines()
    with open(path, errors="replace") as fh:
        return fh.readlines()


def codex():
    roots = [os.path.expanduser("~/.codex/sessions")] + glob.glob(os.path.expanduser("~/.omnigent/codex-native/*/codex-home/sessions"))
    files = []
    for r in roots:
        files += glob.glob(f"{r}/**/*.jsonl", recursive=True) + glob.glob(f"{r}/**/*.jsonl.zst", recursive=True)
    files = sorted(files, key=os.path.getmtime, reverse=True)[:8]
    best = None  # (timestamp, rate_limits)
    for f in files:
        for line in reversed(read_lines(f)):
            if '"rate_limits"' not in line:
                continue
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            rl = (ev.get("payload") or {}).get("rate_limits") or ev.get("rate_limits")
            if not rl or rl.get("limit_id", "codex") != "codex":
                continue
            ts = ev.get("timestamp", "")
            if best is None or ts > best[0]:
                best = (ts, rl)
            break
    if not best:
        return {"pool": "codex", "verdict": "unknown", "source": "no Codex rollout logs with rate_limits"}
    ts, rl = best
    p, s = rl.get("primary") or {}, rl.get("secondary") or {}
    five, week = window(p.get("used_percent"), p.get("resets_at")), window(s.get("used_percent"), s.get("resets_at"))
    age = None
    try:
        age = round((NOW - dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()) / 60)
    except ValueError:
        pass
    return {"pool": "codex", "five_hour": five, "weekly": week, "verdict": verdict(five, week),
            "data_age_min": age, "plan": rl.get("plan_type"),
            "paid_credits": (rl.get("credits") or {}).get("has_credits"),
            "source": "Codex rollout log (updates only when a Codex session runs)"}


def agy():
    try:
        out = subprocess.run(["agy", "usage"], capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.TimeoutExpired) as e:
        return [{"pool": p, "verdict": "unknown", "source": f"agy usage failed: {e}"} for p in ("gemini", "ag-claude")]
    meters = {}
    for line in out.splitlines():
        cols = line.split("\t")
        if len(cols) < 4 or not cols[2].strip().endswith("%"):
            continue
        name, kind, remaining, reset = cols[0].strip(), cols[1].lower(), float(cols[2].strip().rstrip("%")), cols[3].strip()
        try:
            reset_ts = dt.datetime.fromisoformat(reset.replace("Z", "+00:00")).timestamp()
        except ValueError:
            reset_ts = None
        key = "five_hour" if "five" in kind or "5" in kind else "weekly"
        meters.setdefault(name, {})[key] = window(100.0 - remaining, reset_ts)
    res = []
    for pool, label in (("gemini", "Gemini Models"), ("ag-claude", "Claude and GPT models")):
        m = meters.get(label, {})
        res.append({"pool": pool, "five_hour": m.get("five_hour"), "weekly": m.get("weekly"),
                    "verdict": verdict(m.get("five_hour"), m.get("weekly")), "data_age_min": 0,
                    "source": f"agy usage ({label})"})
    return res


def _omnigent_claude_captures():
    roots = {tempfile.gettempdir(), "/tmp", os.environ.get("OMNIGENT_HARNESS_TMP_PARENT", "")}
    files = set()
    for r in filter(None, roots):
        files.update(glob.glob(os.path.join(r, "omnigent-*", "claude-native", "*", "context_raw.json")))
        files.update(glob.glob(os.path.join(r, "claude-native", "*", "context_raw.json")))
    files.update(glob.glob("/var/folders/*/*/T/omnigent-*/claude-native/*/context_raw.json"))
    return sorted(files, key=os.path.getmtime, reverse=True)


def claude():
    for f in _omnigent_claude_captures()[:10]:
        try:
            rl = json.loads(pathlib.Path(f).read_text()).get("rate_limits") or {}
        except (OSError, ValueError):
            continue
        five_raw, week_raw = rl.get("five_hour") or {}, rl.get("seven_day") or {}
        if not five_raw and not week_raw:
            continue
        five = window(five_raw.get("used_percentage"), five_raw.get("resets_at"))
        week = window(week_raw.get("used_percentage"), week_raw.get("resets_at"))
        return {"pool": "claude", "five_hour": five, "weekly": week, "verdict": verdict(five, week),
                "data_age_min": round((NOW - os.path.getmtime(f)) / 60),
                "source": "Omnigent Claude Code status capture (updates while a Claude session is active)"}
    if CLAUDE_CACHE.exists():
        try:
            d = json.loads(CLAUDE_CACHE.read_text())
        except ValueError:
            d = None
        if d:
            five = window(d.get("five_hour_pct"), d.get("five_hour_resets_at"))
            week = window(d.get("weekly_pct"), d.get("weekly_resets_at"))
            return {"pool": "claude", "five_hour": five, "weekly": week, "verdict": verdict(five, week),
                    "data_age_min": round((NOW - d.get("written_at", NOW)) / 60),
                    "source": "claude_statusline_tap cache"}
    return {"pool": "claude", "verdict": "unknown",
            "source": "no Claude Code session has reported usage yet (any Omnigent Claude session will); or /usage"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--pool", choices=["claude", "codex", "gemini", "ag-claude"])
    a = ap.parse_args()
    pools = {}
    if a.pool in (None, "claude"):
        pools["claude"] = claude()
    if a.pool in (None, "codex"):
        pools["codex"] = codex()
    if a.pool in (None, "gemini", "ag-claude"):
        for r in agy():
            pools[r["pool"]] = r
    if a.pool:
        r = pools[a.pool]
        f = (r.get("five_hour") or {}).get("used_pct", "?")
        w = (r.get("weekly") or {}).get("used_pct", "?")
        print(f"{a.pool}: {r['verdict']} (5h {f}%, weekly {w}%; {r['source']})")
        sys.exit({"ok": 0, "warn": 10, "unknown": 10, "handoff": 20}[r["verdict"]])
    if a.json:
        print(json.dumps({"checked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "pools": pools}, indent=1))
        return
    print(f"{'pool':10} {'verdict':8} {'5h used':>8} {'resets':>8} {'week used':>9} {'resets':>8} {'age':>5}  source")
    for r in pools.values():
        f, w = r.get("five_hour") or {}, r.get("weekly") or {}
        fmt = lambda v, s="%": "-" if v is None else f"{v}{s}"
        print(f"{r['pool']:10} {r['verdict']:8} {fmt(f.get('used_pct')):>8} {fmt(f.get('resets_in_min'), 'm'):>8} "
              f"{fmt(w.get('used_pct')):>9} {fmt(w.get('resets_in_min'), 'm'):>8} {fmt(r.get('data_age_min'), 'm'):>5}  {r['source']}")


if __name__ == "__main__":
    main()
