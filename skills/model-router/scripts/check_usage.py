#!/usr/bin/env python3
"""Report each subscription quota pool's usage windows and whether to keep going, warn or hand off.

Pools and where the numbers come from (all read-only):
  codex       ChatGPT Plus / Codex: newest `rate_limits` event in Codex rollout logs
              (~/.codex/sessions and ~/.omnigent/codex-native/*/codex-home/sessions).
  gemini      Google AI Pro, Gemini models in Antigravity: `agy usage`.
  ag-claude   Google AI Pro, "Claude and GPT models" meter in Antigravity: `agy usage`.
  claude      Claude Pro: Omnigent's own statusLine capture for Claude Code sessions
              (<tmp>/omnigent-*/claude-native/<session>/context_raw.json, field `rate_limits`),
              newest file wins. Outside Omnigent: the cache written by claude_statusline_tap.py.

WINDOWS ARE GENERIC. A pool may have any number of windows of any length (5 hours, a day, a week,
a month...). Each window's length comes from the data itself: Codex reports `window_minutes`; Claude
and Antigravity name their windows ("five_hour", "seven_day", "Weekly Limit") and the name is parsed.
Nothing assumes that the vendors share the same windows or reset at the same time of day.

THE VERDICT IS TIME-AWARE. For every window:
  rate      = estimated burn in %/min: the larger of the recent rate (from earlier runs of this script,
              kept in ~/.cache/model-router/usage-history.jsonl) and the window-average rate
              (used / elapsed). The larger one is the safer guess.
  horizon   = CHECK_EVERY + HANDOFF_TAKES minutes (default 20 + 10): how long until we can next act.
  - resets within the horizon and the projected use at reset stays < 98%  -> ok ("push on, it resets soon")
  - otherwise time_to_exhaust = (100 - used) / rate:
      <= horizon, or <= 2% left, or <= 5% left with the reset > 3 x horizon away
        (the window average under-estimates an active session's burn on long windows) -> handoff
      <= 3 x horizon, or >= 85% used                -> warn
      else                                          -> ok
  - window length unknown and no history: fixed fallback thresholds (warn 75%, handoff 90%).
The pool verdict is the worst window. Example: 90% used with 5 min to reset -> ok; 95% used with
4 h to reset -> handoff.

ROOM (for handing work BACK to a pool): every window is ok, the shortest window is <= 50% used, and
no window is >= 85% used. This leaves a margin so sessions don't bounce back and forth.

Usage:
  check_usage.py                 table for all pools and windows
  check_usage.py --json          JSON for all pools
  check_usage.py --pool codex    one line; exit code 0 ok, 10 warn/unknown, 20 handoff
  check_usage.py --pool codex --room   exit 0 if the pool has room to take work back, else 1
  check_usage.py --claude-pick   for background Claude work at <= high effort: prints `claude` (Claude Code
                                 on Claude Pro) or `ag-claude` (same model in Antigravity); exit 0, or 20 if
                                 neither meter can take work

CLAUDE PICK. Google AI Pro's "Claude and GPT models" meter runs the same Opus/Sonnet as Claude Pro, and it
resets whether or not it was used. For background Claude work (no xhigh/max, which Antigravity can't run),
pick `ag-claude` when it is `ok` and any of these holds:
  - Claude Pro is at `warn` or `handoff`;
  - use it or lose it: an ag-claude window resets within LOSE_IT_MIN minutes with >= LOSE_IT_LEFT % unused
    (and every ag-claude window has room for the work);
  - clearly more room: its tightest window has >= MORE_ROOM points more left than Claude Pro's tightest.
Otherwise `claude`. If Claude Pro is unusable and ag-claude is ok, `ag-claude`.
  Tunables (env): MODEL_ROUTER_CHECK_EVERY_MIN (20), MODEL_ROUTER_HANDOFF_TAKES_MIN (10)
"""
import argparse
import datetime as dt
import glob
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

CACHE = pathlib.Path(os.environ.get("MODEL_ROUTER_CACHE", "~/.cache/model-router")).expanduser()
CLAUDE_CACHE = CACHE / "claude-rate-limits.json"
HISTORY = CACHE / "usage-history.jsonl"
# Sandboxed harnesses (Codex's workspace-write sandbox) can't write to ~/.cache but can write to the temp dir.
TMP_CACHE = pathlib.Path(tempfile.gettempdir()) / "model-router"
AGY_CACHE_NAME = "agy-usage.json"
AGY_CACHE_MAX_AGE_MIN = float(os.environ.get("MODEL_ROUTER_AGY_CACHE_MAX_AGE_MIN", 45))
CHECK_EVERY = float(os.environ.get("MODEL_ROUTER_CHECK_EVERY_MIN", 20))
HANDOFF_TAKES = float(os.environ.get("MODEL_ROUTER_HANDOFF_TAKES_MIN", 10))
HORIZON = CHECK_EVERY + HANDOFF_TAKES
FALLBACK_WARN, FALLBACK_HANDOFF = 75.0, 90.0
NOW = time.time()
RANK = {"ok": 0, "unknown": 1, "warn": 2, "handoff": 3}

_NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
        "nine": 9, "ten": 10, "twelve": 12, "fourteen": 14, "twenty-four": 24, "thirty": 30}
_UNIT = {"min": 1, "minute": 1, "h": 60, "hr": 60, "hour": 60, "d": 1440, "day": 1440,
         "w": 10080, "wk": 10080, "week": 10080, "month": 43200}


def length_from_name(name):
    """'five_hour' -> 300, 'seven_day' -> 10080, 'Weekly Limit Remaining' -> 10080, '5h' -> 300, 'Daily' -> 1440."""
    n = name.lower().replace("_", " ").replace("-", " ")
    for word, val in (("weekly", 10080), ("daily", 1440), ("hourly", 60), ("monthly", 43200)):
        if word in n:
            return val
    m = re.search(r"(\d+(?:\.\d+)?|" + "|".join(sorted(_NUM, key=len, reverse=True)) + r")\s*(minutes?|min|hours?|hr|h|days?|d|weeks?|wk|w|months?)\b", n)
    if not m:
        return None
    qty = float(m.group(1)) if m.group(1)[0].isdigit() else _NUM[m.group(1)]
    unit = m.group(2)
    if unit.endswith("s") and unit not in _UNIT:
        unit = unit[:-1]
    return qty * _UNIT.get(unit, 0) or None


def _cache_dirs():
    return [CACHE] if CACHE == TMP_CACHE else [CACHE, TMP_CACHE]


def _write_cache(name, text):
    """Write to the first cache dir that accepts it. Never raises: a read-only sandbox must not break the check."""
    for d in _cache_dirs():
        try:
            d.mkdir(parents=True, exist_ok=True)
            (d / name).write_text(text)
            return True
        except OSError:
            continue
    return False


def load_history():
    rows, seen = [], set()
    for d in _cache_dirs():
        try:
            lines = (d / HISTORY.name).read_text().splitlines()
        except OSError:
            continue
        for line in lines:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            key = (r.get("pool"), r.get("window"), r.get("used"), round(r.get("t", 0)))
            if NOW - r.get("t", 0) < 8 * 86400 and key not in seen:
                seen.add(key)
                rows.append(r)
    rows.sort(key=lambda r: r.get("t", 0))
    return rows


def save_history(rows, new):
    keep = rows + new
    _write_cache(HISTORY.name, "".join(json.dumps(r) + "\n" for r in keep[-5000:]))


def recent_rate(history, pool, name, resets_at, used, observed_at):
    """%/min from the oldest snapshot of the same window instance in the last 90 min (>= 3 min apart)."""
    best = None
    for r in history:
        if r["pool"] != pool or r["window"] != name:
            continue
        if resets_at and r.get("resets_at") and abs(r["resets_at"] - resets_at) > 900:
            continue  # a different instance of the window (it has rolled over since)
        dt_min = (observed_at - r["t"]) / 60
        if 3 <= dt_min <= 90 and r["used"] <= used and (best is None or r["t"] < best["t"]):
            best = r
    if best is None:
        return None
    return (used - best["used"]) / ((observed_at - best["t"]) / 60)


def assess(pool, name, used, resets_at, length_min, observed_at, history):
    """Build one window record with a time-aware verdict."""
    w = {"window": name, "length_min": length_min, "used_pct": None if used is None else round(float(used), 1),
         "resets_at": resets_at, "resets_in_min": None, "rate_pct_per_min": None,
         "exhaust_in_min": None, "verdict": "unknown", "why": "no data"}
    if used is None:
        return w
    used = float(used)
    if resets_at is not None and resets_at <= NOW:
        w.update(used_pct=0.0, resets_in_min=0, verdict="ok", why="window has reset since last reading")
        return w
    r_min = None if resets_at is None else (resets_at - NOW) / 60
    w["resets_in_min"] = None if r_min is None else round(r_min)
    rates = []
    rr = recent_rate(history, pool, name, resets_at, used, observed_at)
    if rr is not None:
        rates.append(rr)
    if length_min and r_min is not None:
        elapsed = length_min - r_min
        if elapsed >= 5:
            rates.append(used / elapsed)
    if not rates:
        v = "handoff" if used >= FALLBACK_HANDOFF else "warn" if used >= FALLBACK_WARN else "ok"
        reason = "window just started, no burn rate yet" if length_min else "window length unknown"
        w.update(verdict=v, why=f"fixed thresholds ({reason}): {used:.0f}% used")
        return w
    rate = max(rates)
    w["rate_pct_per_min"] = round(rate, 3)
    left = 100.0 - used
    if r_min is not None and r_min <= HORIZON and used + rate * r_min < 98:
        w.update(verdict="ok", why=f"resets in {r_min:.0f} min before it can run out (projected {used + rate * r_min:.0f}%)")
        return w
    t_ex = float("inf") if rate <= 0 else left / rate
    w["exhaust_in_min"] = None if t_ex == float("inf") else round(t_ex)
    reset_txt = "" if r_min is None else f", resets in {r_min:.0f} min"
    far_reset = r_min is None or r_min > 3 * HORIZON
    if t_ex <= HORIZON or left <= 2 or (left <= 5 and far_reset):
        w.update(verdict="handoff", why=f"{used:.0f}% used, ~{t_ex:.0f} min to empty at {rate:.2f}%/min{reset_txt}")
    elif t_ex <= 3 * HORIZON or used >= 85:
        w.update(verdict="warn", why=f"{used:.0f}% used, ~{t_ex:.0f} min to empty{reset_txt}")
    else:
        w.update(verdict="ok", why=f"{used:.0f}% used{reset_txt}")
    return w


def pool_record(pool, windows, source, observed_at, extra=None):
    known = [w for w in windows if w["used_pct"] is not None]
    verdict = max((w["verdict"] for w in known), key=RANK.get) if known else "unknown"
    room = bool(known) and all(w["verdict"] == "ok" for w in known)
    if room:
        lengths = [w for w in known if w["length_min"]]
        shortest = min(lengths, key=lambda w: w["length_min"]) if lengths else known[0]
        room = shortest["used_pct"] <= 50 and all(w["used_pct"] < 85 for w in known)
    rec = {"pool": pool, "verdict": verdict, "room": room, "windows": windows, "source": source,
           "data_age_min": None if observed_at is None else round((NOW - observed_at) / 60)}
    rec.update(extra or {})
    return rec


LOSE_IT_MIN = 90     # ag-claude window resetting this soon ...
LOSE_IT_LEFT = 40    # ... with at least this much unused -> use it first
MORE_ROOM = 20       # percentage points of extra headroom that make ag-claude the better meter


def slack(rec):
    """Headroom of a pool's tightest window, in % left; None if unknown."""
    known = [w for w in rec["windows"] if w["used_pct"] is not None]
    return min(100.0 - w["used_pct"] for w in known) if known else None


def claude_pick(cl, ag):
    """Choose the meter for background Claude work at <= high effort. Returns (pool or None, reason)."""
    cl_ok, ag_ok = cl["verdict"] == "ok", ag["verdict"] == "ok"
    if not ag_ok:
        if cl["verdict"] in ("ok", "warn"):
            return "claude", f"ag-claude is {ag['verdict']}"
        if cl["verdict"] == "unknown":
            return "claude", "ag-claude unusable; Claude Pro usage unknown, watch it"
        return None, f"claude is {cl['verdict']} and ag-claude is {ag['verdict']}"
    if cl["verdict"] in ("warn", "handoff", "unknown"):
        return "ag-claude", f"Claude Pro is {cl['verdict']}; ag-claude is ok"
    for w in ag["windows"]:
        r, u = w.get("resets_in_min"), w["used_pct"]
        if r is not None and u is not None and r <= LOSE_IT_MIN and 100 - u >= LOSE_IT_LEFT and ag["room"]:
            return "ag-claude", f"use it or lose it: ag-claude {w['window']} resets in {r:.0f} min with {100 - u:.0f}% unused"
    sc, sa = slack(cl), slack(ag)
    if sc is not None and sa is not None and sa >= sc + MORE_ROOM:
        return "ag-claude", f"ag-claude has more room ({sa:.0f}% vs {sc:.0f}% left in the tightest window)"
    return "claude", f"Claude Pro has room ({'?' if sc is None else f'{sc:.0f}'}% vs ag-claude {'?' if sa is None else f'{sa:.0f}'}% left)"


def read_lines(path):
    if path.endswith(".zst"):
        try:
            return subprocess.run(["zstd", "-dc", path], capture_output=True, text=True, timeout=30).stdout.splitlines()
        except (OSError, subprocess.TimeoutExpired):
            return []
    with open(path, errors="replace") as fh:
        return fh.readlines()


def iso_to_ts(s):
    try:
        return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def codex(history):
    roots = [os.path.expanduser("~/.codex/sessions")] + glob.glob(os.path.expanduser("~/.omnigent/codex-native/*/codex-home/sessions"))
    files = []
    for r in roots:
        files += glob.glob(f"{r}/**/*.jsonl", recursive=True) + glob.glob(f"{r}/**/*.jsonl.zst", recursive=True)
    best = None
    for f in sorted(files, key=os.path.getmtime, reverse=True)[:8]:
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
            if best is None or ev.get("timestamp", "") > best[0]:
                best = (ev.get("timestamp", ""), rl)
            break
    if not best:
        return pool_record("codex", [], "no Codex rollout logs with rate_limits", None)
    ts, rl = best
    obs = iso_to_ts(ts) or NOW
    windows = []
    for key, val in rl.items():  # primary, secondary, and any future window
        if isinstance(val, dict) and "used_percent" in val:
            length = val.get("window_minutes")
            name = f"{key} ({length / 60:g}h)" if length else key
            windows.append(assess("codex", name, val.get("used_percent"), val.get("resets_at"), length, obs, history))
    return pool_record("codex", windows, "Codex rollout log (updates while a Codex session runs)", obs,
                       {"plan": rl.get("plan_type"), "paid_credits": (rl.get("credits") or {}).get("has_credits")})


def _agy_cached():
    """Newest cached `agy usage` output: (text, observed_at) or (None, None)."""
    best = (None, None)
    for d in _cache_dirs():
        try:
            c = json.loads((d / AGY_CACHE_NAME).read_text())
        except (OSError, ValueError):
            continue
        if c.get("out") and (best[1] is None or c.get("t", 0) > best[1]):
            best = (c["out"], c.get("t", 0))
    return best


def agy(history):
    out, obs, err = "", NOW, ""
    try:
        out = subprocess.run(["agy", "usage"], capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.TimeoutExpired) as e:
        err = str(e)
    if "%" in out:
        _write_cache(AGY_CACHE_NAME, json.dumps({"t": NOW, "out": out}))
    else:
        # Inside a no-network sandbox `agy usage` prints nothing. Use a recent reading from an unsandboxed run.
        cached, t = _agy_cached()
        if cached and NOW - t <= AGY_CACHE_MAX_AGE_MIN * 60:
            out, obs = cached, t
        else:
            why = err or "no output (no network in this sandbox?)"
            age = "" if not cached else f"; cached reading is {(NOW - t) / 60:.0f} min old"
            return [pool_record(p, [], f"agy usage failed: {why}{age}. Run check_usage.py outside the sandbox.", None)
                    for p in ("gemini", "ag-claude")]
    meters = {}
    for line in out.splitlines():
        cols = [c.strip() for c in line.split("\t")]
        if len(cols) < 4 or not cols[2].endswith("%"):
            continue
        meter, label, pct, reset = cols[0], cols[1], cols[2], cols[3]
        remaining = float(pct.rstrip("%"))
        used = remaining if "used" in label.lower() and "remaining" not in label.lower() else 100.0 - remaining
        name = re.sub(r"\s*(limit)?\s*(remaining|used)\s*$", "", label, flags=re.I).strip() or label
        meters.setdefault(meter, []).append(assess(
            "gemini" if meter.lower().startswith("gemini") else "ag-claude",
            name, used, iso_to_ts(reset), length_from_name(label), obs, history))
    res = []
    # Match on the leading word: Antigravity has called the second meter both "Claude and GPT models" and "Claude models".
    for pool, label, word in (("gemini", "Gemini Models", "gemini"), ("ag-claude", "Claude and GPT models", "claude")):
        ws = next((v for k, v in meters.items() if k.lower().split()[0] == word), [])
        src = f"agy usage ({label})" + ("" if obs == NOW else f", cached {(NOW - obs) / 60:.0f} min ago")
        res.append(pool_record(pool, ws, src, obs))
    return res


def _omnigent_claude_captures():
    roots = {tempfile.gettempdir(), "/tmp", os.environ.get("OMNIGENT_HARNESS_TMP_PARENT", "")}
    files = set()
    for r in filter(None, roots):
        files.update(glob.glob(os.path.join(r, "omnigent-*", "claude-native", "*", "context_raw.json")))
        files.update(glob.glob(os.path.join(r, "claude-native", "*", "context_raw.json")))
    files.update(glob.glob("/var/folders/*/*/T/omnigent-*/claude-native/*/context_raw.json"))
    return sorted(files, key=os.path.getmtime, reverse=True)


def claude(history):
    for f in _omnigent_claude_captures()[:10]:
        try:
            rl = json.loads(pathlib.Path(f).read_text()).get("rate_limits") or {}
        except (OSError, ValueError):
            continue
        obs = os.path.getmtime(f)
        windows = [assess("claude", key, val.get("used_percentage", val.get("used_percent")),
                          val.get("resets_at") if not isinstance(val.get("resets_at"), str) else iso_to_ts(val["resets_at"]),
                          val.get("window_minutes") or length_from_name(key), obs, history)
                   for key, val in rl.items() if isinstance(val, dict)]
        if windows:
            return pool_record("claude", windows, "Omnigent Claude Code status capture (updates while a Claude session is active)", obs)
    if CLAUDE_CACHE.exists():
        try:
            d = json.loads(CLAUDE_CACHE.read_text())
        except ValueError:
            d = {}
        obs = d.get("written_at", NOW)
        windows = [assess("claude", "five_hour", d.get("five_hour_pct"), d.get("five_hour_resets_at"), 300, obs, history),
                   assess("claude", "seven_day", d.get("weekly_pct"), d.get("weekly_resets_at"), 10080, obs, history)]
        if any(w["used_pct"] is not None for w in windows):
            return pool_record("claude", windows, "claude_statusline_tap cache", obs)
    return pool_record("claude", [], _claude_unknown_reason(), None)


def _claude_unknown_reason():
    """Say why Claude usage is missing. Claude Code sends `rate_limits` only when it sees a valid Claude.ai
    subscription login; with an expired or misclassified login, sessions still run but report no usage."""
    has_capture = bool(_omnigent_claude_captures())
    try:
        status = subprocess.run(["claude", "auth", "status", "--text"], capture_output=True, text=True,
                                timeout=15, env={k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}).stdout
    except (OSError, subprocess.TimeoutExpired):
        status = ""
    if re.search(r"expired|log in again|not logged in", status, re.I):
        return ("Claude Code's login has expired, so it reports no plan usage (sessions may still run). "
                "Ask the user to run `claude auth login --claudeai` in a terminal, then start a new Claude session")
    if has_capture:
        return ("Claude sessions report no rate_limits: Claude Code doesn't see a Pro/Max login. "
                "Ask the user to check `claude auth status --text` and run `claude auth login --claudeai`")
    return "no Claude Code session has reported usage yet (any Omnigent Claude session will); or /usage"


def snapshots(pools):
    out = []
    for p in pools.values():
        obs = NOW - 60 * (p.get("data_age_min") or 0)
        for w in p["windows"]:
            if w["used_pct"] is not None:
                out.append({"t": obs, "pool": p["pool"], "window": w["window"], "used": w["used_pct"], "resets_at": w["resets_at"]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--pool", choices=["claude", "codex", "gemini", "ag-claude"])
    ap.add_argument("--room", action="store_true", help="with --pool: exit 0 if the pool has room to take work back")
    ap.add_argument("--claude-pick", action="store_true",
                    help="print `claude` or `ag-claude`: the meter for background Claude work at <= high effort")
    a = ap.parse_args()
    if a.claude_pick and a.pool:
        ap.error("--claude-pick checks both Claude meters; don't combine it with --pool")
    history = load_history()
    pools = {}
    if a.pool in (None, "claude"):
        pools["claude"] = claude(history)
    if a.pool in (None, "codex") and not a.claude_pick:
        pools["codex"] = codex(history)
    if a.pool in (None, "gemini", "ag-claude"):
        for r in agy(history):
            pools[r["pool"]] = r
    # remember readings (dedup identical readings) so the next run can estimate the recent burn rate
    seen = {(r["pool"], r["window"], r["used"], round(r["t"])) for r in history}
    save_history(history, [s for s in snapshots(pools) if (s["pool"], s["window"], s["used"], round(s["t"])) not in seen])

    if a.claude_pick:
        pick, why = claude_pick(pools["claude"], pools["ag-claude"])
        print(f"{pick or 'none'}: {why}")
        sys.exit(0 if pick else 20)
    if a.pool:
        r = pools[a.pool]
        worst = max(r["windows"], key=lambda w: RANK[w["verdict"]], default=None)
        why = worst["why"] if worst else r["source"]
        if a.room:
            print(f"{a.pool}: room={'yes' if r['room'] else 'no'} (verdict {r['verdict']}; {why})")
            sys.exit(0 if r["room"] else 1)
        print(f"{a.pool}: {r['verdict']} ({why})")
        sys.exit({"ok": 0, "warn": 10, "unknown": 10, "handoff": 20}[r["verdict"]])
    if a.json:
        print(json.dumps({"checked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                          "horizon_min": HORIZON, "pools": pools}, indent=1))
        return
    fmt = lambda v, s="": "-" if v is None else f"{v}{s}"
    print(f"{'pool':10} {'verdict':8} {'room':4}  {'window':14} {'used':>6} {'resets':>8} {'%/min':>6} {'empty in':>8}  why")
    for r in pools.values():
        rows = r["windows"] or [None]
        for i, w in enumerate(rows):
            head = f"{r['pool']:10} {r['verdict']:8} {('yes' if r['room'] else 'no'):4}" if i == 0 else " " * 24
            if w is None:
                print(f"{head}  {'-':14} {'-':>6} {'-':>8} {'-':>6} {'-':>8}  {r['source']}")
                continue
            print(f"{head}  {w['window'][:14]:14} {fmt(w['used_pct'], '%'):>6} {fmt(w['resets_in_min'], 'm'):>8} "
                  f"{fmt(w['rate_pct_per_min']):>6} {fmt(w['exhaust_in_min'], 'm'):>8}  {w['verdict']}: {w['why']}")


if __name__ == "__main__":
    main()
