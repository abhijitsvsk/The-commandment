#!/usr/bin/env python3
"""
benchmark_latency_v5.py
Canonical Python 3.14 single-threaded CPU latency harness for Router v5
(AMD-D8-B, AMD-D8-C Revision 2).

Contract:
- Warmup: 1 full untimed pass over benchmark prompt schedule (AMD-D8-B amendment).
- GC: gc.disable() across timed loop, restored deterministically via try/finally.
- Timer: time.perf_counter_ns(), strictly timing router.route(q) only.
- Excludes disk I/O, index initialization (measured separately as Cold-Start), and
  telemetry/diagnostic sinks.
- Nearest-rank percentiles: index = ceil(p * N) - 1 (P95=7599 for N=8000; 7694 for N=8100).
- Supplementary legacy comparison: int(p * N) with Max capped at N - 1.
- Strict proposed pass boundary: P95 < 50.0 ms.
"""

import argparse
import gc
import json
import math
import os
import platform
import sys
import time
from typing import Callable


def nearest_rank_index(p: float, n: int) -> int:
    if n <= 0:
        raise ValueError("N must be positive")
    idx = math.ceil(p * n) - 1
    return max(0, min(n - 1, idx))


def legacy_index(p: float, n: int) -> int:
    if n <= 0:
        raise ValueError("N must be positive")
    return max(0, min(n - 1, int(n * p)))


def run_latency_benchmark(
    router_factory: Callable[[], object],
    prompts: list[str],
    repetitions: int = 100,
    warmup_passes: int = 1,
    strict_p95_limit_ms: float = 50.0,
) -> dict:
    if not prompts or repetitions <= 0:
        raise ValueError("Prompts must be non-empty and repetitions positive")

    # Separate Cold-Start measurement
    tc0 = time.perf_counter_ns()
    router = router_factory()
    tc1 = time.perf_counter_ns()
    cold_start_ms = (tc1 - tc0) / 1_000_000.0

    # Full-pass warmup (excluded from timed statistics)
    tw0 = time.perf_counter_ns()
    for _ in range(warmup_passes):
        for q in prompts:
            _ = router.route(q)
    tw1 = time.perf_counter_ns()
    warmup_ms = (tw1 - tw0) / 1_000_000.0

    expected_n = len(prompts) * repetitions
    latencies_ns: list[int] = []

    gc_was_enabled = gc.isenabled()
    gc.disable()
    try:
        wall0 = time.perf_counter_ns()
        for _ in range(repetitions):
            for q in prompts:
                t0 = time.perf_counter_ns()
                _ = router.route(q)
                t1 = time.perf_counter_ns()
                latencies_ns.append(t1 - t0)
        wall1 = time.perf_counter_ns()
    finally:
        if gc_was_enabled:
            gc.enable()
        gc.collect()

    assert len(latencies_ns) == expected_n
    total_wall_s = (wall1 - wall0) / 1_000_000_000.0

    l_sorted = sorted(x / 1_000_000.0 for x in latencies_ns)
    n = len(l_sorted)

    nr_indices = {
        "p50": nearest_rank_index(0.50, n),
        "p90": nearest_rank_index(0.90, n),
        "p95": nearest_rank_index(0.95, n),
        "p99": nearest_rank_index(0.99, n),
        "max": n - 1,
    }
    leg_indices = {
        "p50": legacy_index(0.50, n),
        "p90": legacy_index(0.90, n),
        "p95": legacy_index(0.95, n),
        "p99": legacy_index(0.99, n),
        "max": n - 1,
    }

    p95_ms = l_sorted[nr_indices["p95"]]

    return {
        "environment": {
            "python_executable": sys.executable,
            "python_version": sys.version.split()[0],
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "cpu_count": os.cpu_count(),
            "single_threaded_loop": True,
        },
        "schedule": {
            "prompt_count": len(prompts),
            "warmup_passes": warmup_passes,
            "warmup_invocations": len(prompts) * warmup_passes,
            "repetitions": repetitions,
            "total_invocations": n,
            "gc_disabled_during_timing": True,
            "gc_restored_state": gc.isenabled(),
        },
        "cold_start_ms": round(cold_start_ms, 4),
        "warmup_ms": round(warmup_ms, 4),
        "total_wall_s": round(total_wall_s, 4),
        "throughput_qps": round(n / total_wall_s, 2) if total_wall_s > 0 else 0.0,
        "mean_ms": round(sum(l_sorted) / n, 4),
        "nearest_rank_indices": nr_indices,
        "nearest_rank_ms": {
            k: round(l_sorted[idx], 4) for k, idx in nr_indices.items()
        },
        "legacy_indices_supplementary": leg_indices,
        "legacy_ms_supplementary": {
            k: round(l_sorted[idx], 4) for k, idx in leg_indices.items()
        },
        "strict_threshold_ms": strict_p95_limit_ms,
        "passes_strict_p95_lt_50ms": bool(p95_ms < strict_p95_limit_ms),
    }


def synthetic_smoke_prompts(count: int = 80) -> list[str]:
    """
    Deterministic synthetic-only prompt schedule (80 prompts) for AUTH-05 harness
    smoke verification. Zero access to historical, dev-ext, or confirmation corpora.
    """
    seeds = [
        "Implement an LRU eviction cache in TypeScript with doubly linked nodes",
        "Audit WCAG contrast compliance and optimize hero image LCP latency",
        "Set up Google Cloud Workload Identity Federation and run gcloud storage commands",
        "Deploy AWS Lambda with S3 event triggers using AWS SAM CLI",
        "Check session cookies for SameSite failures and inspect request headers",
        "Create a GSD phase plan, review roadmap dependencies, and audit UAT criteria",
        "Debug Node.js heap snapshot retainers for detached DOM OOM issues",
        "Migrate PostgreSQL RDS from AWS to Cloud SQL using gcloud CLI",
        "I'd like to audit ARIA modals using Chrome DevTools and check partitioned cookies",
        "Write a Bash script to monitor root filesystem usage",
    ]
    return [seeds[i % len(seeds)] for i in range(count)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Router v5 Latency Harness (AMD-D8-B)")
    parser.add_argument("--synthetic-smoke", action="store_true", help="Run 8000-invocation synthetic smoke benchmark (no corpus access)")
    parser.add_argument("--exp", default="E-5", help="Experiment preset for synthetic smoke")
    args = parser.parse_args()

    if not args.synthetic_smoke:
        print("Refusing non-synthetic corpus run without explicit AUTH-06 authorization and --prompts-file.", file=sys.stderr)
        sys.exit(2)

    v5_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, v5_dir)
    from the_commandment_router_v5 import TheCommandmentRouterV5

    def factory():
        return TheCommandmentRouterV5(
            use_enriched_meta=True,
            use_synonyms=True,
            use_decomposition=True,
            use_hierarchy=True,
            sub_aspect_weight=0.8,
        )

    res = run_latency_benchmark(
        router_factory=factory,
        prompts=synthetic_smoke_prompts(80),
        repetitions=100,
        warmup_passes=1,
    )
    print(json.dumps(res, indent=2))
