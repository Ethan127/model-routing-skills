#!/usr/bin/env python3
"""Download Epoch AI's benchmark data and rank model *variants* (model_version incl. effort suffix).

Epoch publishes two CSVs:
  https://epoch.ai/data/eci_scores.csv              - Epoch Capabilities Index per model
  https://epoch.ai/data/processed_data_for_eci.csv  - per-benchmark scores; model_version carries
                                                       the effort, e.g. gpt-6.2-astra_max
Usage:
  python3 -I epoch_rank.py OUTDIR [--top 12] [--since 2026-01-01] [--match REGEX]
Writes OUTDIR/eci.csv, OUTDIR/bench.csv and prints rankings for benchmarks that have at least
one result dated on/after --since. Run with -I and keep OUTDIR separate from this script.
"""
import argparse
import collections
import csv
import pathlib
import re
import urllib.request

URLS = {
    "eci.csv": "https://epoch.ai/data/eci_scores.csv",
    "bench.csv": "https://epoch.ai/data/processed_data_for_eci.csv",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("--top", type=int, default=12)
    ap.add_argument("--since", default="2026-01-01")
    ap.add_argument("--match", default="", help="only show variants matching this regex")
    args = ap.parse_args()

    out = pathlib.Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for name, url in URLS.items():
        req = urllib.request.Request(url, headers={"User-Agent": "model-router-refresh"})
        (out / name).write_bytes(urllib.request.urlopen(req, timeout=60).read())

    print("# Epoch Capabilities Index (top 30)")
    eci = sorted(csv.DictReader((out / "eci.csv").open()), key=lambda r: -float(r["eci"] or 0))
    for r in eci[:30]:
        print(f"  {float(r['eci']):7.2f} ({r['eci_ci_low']}-{r['eci_ci_high']})  {r['Model']}  [{r['date']}]")

    pat = re.compile(args.match) if args.match else None
    by = collections.defaultdict(list)
    for r in csv.DictReader((out / "bench.csv").open()):
        by[r["benchmark"]].append(r)
    for bench, rs in sorted(by.items(), key=lambda kv: max(x["date"] for x in kv[1]), reverse=True):
        if max(x["date"] for x in rs) < args.since:
            continue
        rs = sorted(rs, key=lambda r: -float(r["performance"]))
        if pat:
            rs = [r for r in rs if pat.search(r["model_version"])]
        print(f"\n## {bench} (n={len(rs)})")
        for r in rs[: args.top]:
            print(f"  {float(r['performance']):.3f}  {r['model_version']}  [{r['date']}]")


if __name__ == "__main__":
    main()
