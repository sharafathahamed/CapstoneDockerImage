#!/usr/bin/env python3
"""Summarise one or more k6 CSV files: p50/p95/p99 latency (ms) and error rate per load stage.

Usage: python3 scripts/summarise.py results/*.csv  > results/summary.md
"""
import csv, sys
from collections import defaultdict

print("| file | stage | requests | p50 ms | p95 ms | p99 ms | error % |\n|---|---|---:|---:|---:|---:|---:|")
for path in sys.argv[1:]:
    dur, fail = defaultdict(list), defaultdict(list)
    for row in csv.DictReader(open(path)):
        stage = row.get("scenario") or "all"
        if row["metric_name"] == "http_req_duration":
            dur[stage].append(float(row["metric_value"]))
        elif row["metric_name"] == "http_req_failed":
            fail[stage].append(float(row["metric_value"]))
    for stage in sorted(dur, key=lambda s: int("".join(c for c in s if c.isdigit()) or 0)):
        xs = sorted(dur[stage]); q = lambda p: xs[min(len(xs) - 1, int(p * len(xs)))]
        err = 100 * sum(fail[stage]) / max(1, len(fail[stage]))
        print(f"| {path} | {stage} | {len(xs)} | {q(.5):.1f} | {q(.95):.1f} | {q(.99):.1f} | {err:.2f} |")
