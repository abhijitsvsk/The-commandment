#!/usr/bin/env python3
"""
benchmark_smoke_b0_b2.py
SPEC.md smoke latency harness for Track B DRR B0-B2:
- 80 warmup calls + 8,000 timed calls (80 fixed synthetic prompts x 100 repetitions).
- Single-thread CPU execution, GC disabled inside timed loop and restored via finally.
- time.perf_counter_ns(), nearest-rank percentile indexing ceil(p * N) - 1 (P95 idx=7599).
- Retains all outliers, reports cold start, mean, P50, P90, P95, P99, max, and environment.
"""

import gc
import json
import math
import os
import platform
import sys
import time

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, THIS_DIR)

from drr_gate import ImmutableGateEngine
from drr_router import TheCommandmentDRRRouter


BASE_PROMPTS_16 = [
    "Deploy an AWS Lambda function with S3 event triggers using SAM CLI",
    "Write a Python function to reverse a binary tree cleanly",
    "How do I optimize my page Largest Contentful Paint image assets?",
    "Check context window token usage via ContextGuard and search Google developer docs",
    "Help me plan a GSD milestone phase and run parallel execution waves",
    "Create a Google Sheet formula and inspect cookies in Chrome DevTools",
    "Configure Workload Identity Federation and migrate AWS S3 buckets to GCP Cloud Storage",
    "Debug memory leaks in embedded firmware running on Cortex-M microcontroller",
    "Inspect Chrome extension manifest v3 declarativeNetRequest side panel rules",
    "Decompile Mach-O binary and inspect strings with reverse engineer tools",
    "Audit WCAG color contrast and aria-expanded accessibility defects",
    "Set up background cron scheduled automation to triage notifications",
    "Write a CSS popover and view transition animation in modern web UI",
    "Set up application default credentials for gcloud storage commands",
    "Analyze knowledge graph clustered communities with graphify",
    "Debug detached DOM nodes causing V8 heap snapshot memory bloat",
]

# Deterministic 80 fixed synthetic prompts
SMOKE_PROMPTS_80 = [f"{BASE_PROMPTS_16[i % len(BASE_PROMPTS_16)]} [case {i:02d}]" for i in range(80)]


def nearest_rank(sorted_vals: list[float], p: float) -> tuple[int, float]:
    n = len(sorted_vals)
    idx = math.ceil(p * n) - 1
    idx = max(0, min(n - 1, idx))
    return idx, sorted_vals[idx]


def run_smoke_for_config(router: TheCommandmentDRRRouter) -> dict:
    # Cold start measurement (1 uncached call)
    t_cold0 = time.perf_counter_ns()
    router.route(SMOKE_PROMPTS_80[0])
    cold_ms = (time.perf_counter_ns() - t_cold0) / 1_000_000.0

    # 80 warmups (no timing recorded)
    for q in SMOKE_PROMPTS_80:
        router.route(q)

    # 8,000 timed calls = 80 prompts x 100 repetitions
    latencies_ns = []
    was_gc = gc.isenabled()
    gc.disable()
    try:
        for _ in range(100):
            for q in SMOKE_PROMPTS_80:
                t0 = time.perf_counter_ns()
                router.route(q)
                t1 = time.perf_counter_ns()
                latencies_ns.append(t1 - t0)
    finally:
        if was_gc:
            gc.enable()

    ms_sorted = sorted(x / 1_000_000.0 for x in latencies_ns)
    n = len(ms_sorted)
    p50_i, p50 = nearest_rank(ms_sorted, 0.50)
    p90_i, p90 = nearest_rank(ms_sorted, 0.90)
    p95_i, p95 = nearest_rank(ms_sorted, 0.95)
    p99_i, p99 = nearest_rank(ms_sorted, 0.99)
    mean_ms = sum(ms_sorted) / n

    return {
        "config_id": router.config_id,
        "timed_calls": n,
        "warmup_calls": len(SMOKE_PROMPTS_80),
        "cold_start_ms": round(cold_ms, 4),
        "mean_ms": round(mean_ms, 4),
        "p50_ms": round(p50, 4),
        "p90_ms": round(p90, 4),
        "p95_ms": round(p95, 4),
        "p95_index": p95_i,
        "p99_ms": round(p99, 4),
        "max_ms": round(ms_sorted[-1], 4),
        "passes_strict_p95_lt_50ms": p95 < 50.0,
        "indices": {"p50": p50_i, "p90": p90_i, "p95": p95_i, "p99": p99_i},
    }


def main():
    root = os.path.abspath(os.path.join(THIS_DIR, "..", ".."))
    shared_gate = ImmutableGateEngine(
        profiles_97_path=os.path.join(root, "commandment_phase1", "profiles.json"),
        v4_metadata_path=os.path.join(root, "commandment_phase2", "architecture_investigation", "indexes", "skill_metadata_router_v4.json"),
    )
    results = {}
    for cid in TheCommandmentDRRRouter.SUPPORTED_CONFIGS:
        gc.collect()
        r = TheCommandmentDRRRouter(cid, shared_gate=shared_gate)
        results[cid] = run_smoke_for_config(r)

    payload = {
        "benchmark_type": "SYNTHETIC_SMOKE_ONLY_NOT_QUALIFICATION",
        "schedule": "80 warmup calls + 80 fixed synthetic prompts x 100 repetitions = 8000 timed calls",
        "environment": {
            "python_version": sys.version,
            "executable": sys.executable,
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
        },
        "results": results,
    }
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
