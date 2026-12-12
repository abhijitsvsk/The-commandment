#!/usr/bin/env python3
"""Sprint 03 Workstream B — Individual-Observation Latency & Alternative Runtime Benchmark.

Preserves EVERY individual observation (`warmup_ms`, `observations_ms`, `exit_codes`) alongside
sample schedule, environmental details, and nearest-rank percentiles (`ceil(p * N) - 1`).
Tests stdlib-only alternatives to per-turn `cmd /c python` startup inside an ephemeral sandbox
while keeping production `.agents/hooks.json` completely unmodified.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import platform
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any

_SPRINT03_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _SPRINT03_DIR.parents[1]
if str(_SPRINT03_DIR) not in sys.path:
    sys.path.insert(0, str(_SPRINT03_DIR))

from prototype.l1_infrastructure import scan_managed_catalog  # noqa: E402
from prototype.l2_knowledge import build_knowledge_index  # noqa: E402
from prototype.l3_intelligence import SyntheticDRRB2AAdapter  # noqa: E402
from prototype.l4_orchestration import CommandmentOrchestrator  # noqa: E402
from prototype.l5_platform import AntigravityHookAdapter, MockAntigravityHost  # noqa: E402


PY314 = Path(r"C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe")
PY_EXE = str(PY314 if PY314.is_file() else Path(sys.executable))
PROD_HOOKS = _REPO_ROOT / ".agents" / "hooks.json"


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def summarize(observations_ms: list[float], warmup_ms: list[float], exit_codes: list[int]) -> dict[str, Any]:
    s = sorted(observations_ms)
    n = len(s)

    def pct(p: float) -> float:
        idx = max(0, min(n - 1, math.ceil(p * n) - 1))
        return round(s[idx], 4)

    return {
        "warmup_count": len(warmup_ms),
        "timed_count": n,
        "nonzero_exit_count": sum(1 for c in exit_codes if c != 0),
        "cold_first_warmup_ms": round(warmup_ms[0], 4) if warmup_ms else None,
        "min_ms": round(s[0], 4),
        "p50_ms": pct(0.50),
        "p95_ms": pct(0.95),
        "p99_ms": pct(0.99),
        "max_ms": round(s[-1], 4),
        "mean_ms": round(sum(s) / n, 4),
        "warmup_observations_ms": [round(x, 4) for x in warmup_ms],
        "observations_ms": [round(x, 4) for x in observations_ms],
        "exit_codes": exit_codes,
    }


def _run_subprocess_bench(
    *,
    args: list[str] | str,
    shell: bool,
    stdin_payload: str | None,
    warmup: int,
    timed: int,
    env: dict[str, str] | None = None,
) -> dict[str, Any]:
    warm_list: list[float] = []
    obs_list: list[float] = []
    codes: list[int] = []
    for i in range(warmup + timed):
        t0 = time.perf_counter_ns()
        proc = subprocess.run(
            args,
            shell=shell,
            input=stdin_payload,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=15,
            env=env,
            check=False,
        )
        dt_ms = (time.perf_counter_ns() - t0) / 1_000_000.0
        if i < warmup:
            warm_list.append(dt_ms)
        else:
            obs_list.append(dt_ms)
            codes.append(int(proc.returncode))
    return summarize(obs_list, warm_list, codes)


def run_all_benchmarks() -> dict[str, Any]:
    prod_before = _sha256_file(PROD_HOOKS)
    results: dict[str, Any] = {}

    with tempfile.TemporaryDirectory(prefix="s03_bench_") as tmp:
        sb = Path(tmp)
        mroot = sb / "managed_skills"
        for idx_s in range(8):
            sid = f"synth-skill-{idx_s:02d}"
            desc = (
                "Extract tables merge pages split rotate watermark ocr scanned pdf forms acroform"
                if idx_s == 0
                else f"Synthetic helper skill domain_{idx_s} token_{idx_s}_a token_{idx_s}_b"
            )
            p = mroot / sid / "SKILL.md"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(f"---\nname: {sid}\ndescription: {desc}\n---\nBody {sid}.\n", encoding="utf-8")

        catalog = scan_managed_catalog([(mroot, "bench_synthetic")])
        index = build_knowledge_index(catalog)
        router = SyntheticDRRB2AAdapter(index)
        orch = CommandmentOrchestrator(catalog, router, dedup_within_session=False)
        adapter = AntigravityHookAdapter(orch, timeout_ms=50.0)
        host = MockAntigravityHost(adapter)

        sample_q = "Extract tables, merge pages, split, rotate, watermark, OCR scanned PDF forms acroform"
        stdin_obj = json.dumps({"conversationId": "bench-sess", "lastUserInput": sample_q})

        # 1. Prototype in-process warm end-to-end (L4+L5 MockHost) N=500
        warm_inproc: list[float] = []
        obs_inproc: list[float] = []
        codes_inproc: list[int] = []
        for i in range(20 + 500):
            t0 = time.perf_counter_ns()
            turn = host.simulate_user_turn(conversation_id=f"s-{i}", user_input=sample_q)
            dt_ms = (time.perf_counter_ns() - t0) / 1_000_000.0
            assert turn["routing_status"] == "ROUTED"
            if i < 20:
                warm_inproc.append(dt_ms)
            else:
                obs_inproc.append(dt_ms)
                codes_inproc.append(0)
        results["prototype_in_process_warm_l3_to_l5"] = summarize(obs_inproc, warm_inproc, codes_inproc)

        # 2. Persistent loopback TCP daemon serving L3-L5 (warm connected client N=500)
        stop_flag = threading.Event()
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.bind(("127.0.0.1", 0))
        srv.listen(16)
        srv.settimeout(0.2)
        port = srv.getsockname()[1]

        def _serve() -> None:
            while not stop_flag.is_set():
                try:
                    conn, _ = srv.accept()
                except TimeoutError:
                    continue
                with conn:
                    buf = bytearray()
                    while True:
                        chunk = conn.recv(65536)
                        if not chunk:
                            break
                        buf.extend(chunk)
                    out_s, _ = adapter.handle_hook_json(buf.decode("utf-8").strip())
                    conn.sendall(out_s.encode("utf-8"))

        t_srv = threading.Thread(target=_serve, daemon=True)
        t_srv.start()
        try:
            warm_ipc: list[float] = []
            obs_ipc: list[float] = []
            codes_ipc: list[int] = []
            payload_b = stdin_obj.encode("utf-8")
            for i in range(20 + 500):
                t0 = time.perf_counter_ns()
                with socket.create_connection(("127.0.0.1", port), timeout=5.0) as cli:
                    cli.sendall(payload_b)
                    cli.shutdown(socket.SHUT_WR)
                    chunks = []
                    while True:
                        chunk = cli.recv(65536)
                        if not chunk:
                            break
                        chunks.append(chunk)
                    rep = b"".join(chunks)
                dt_ms = (time.perf_counter_ns() - t0) / 1_000_000.0
                ok_code = 0 if b"injectSteps" in rep else 1
                if i < 20:
                    warm_ipc.append(dt_ms)
                else:
                    obs_ipc.append(dt_ms)
                    codes_ipc.append(ok_code)
            results["persistent_loopback_tcp_daemon_client"] = summarize(obs_ipc, warm_ipc, codes_ipc)
        finally:
            stop_flag.set()
            t_srv.join(timeout=2.0)
            srv.close()

        # Minimal standalone stdlib hook script matching L5 contract inside sandbox
        one_shot_hook = sb / "one_shot_hook.py"
        managed_target = mroot / "synth-skill-00" / "SKILL.md"
        one_shot_hook.write_text(
            "\n".join([
                "import json, sys",
                "raw = sys.stdin.read()",
                "p = json.loads(raw) if raw.strip() else {}",
                "q = str(p.get('lastUserInput', '')).lower()",
                "if 'pdf' in q:",
                f"    txt = open(r'{str(managed_target)}', 'r', encoding='utf-8').read()",
                "    print(json.dumps({'injectSteps': [{'systemMessage': {'systemMessage': txt}}]}))",
                "else:",
                "    print('{}')",
            ]),
            encoding="utf-8",
        )

        # 3 & 4: Direct Python default vs Python -S (skips site.py import), no cmd /c
        results["direct_python_default_startup"] = _run_subprocess_bench(
            args=[PY_EXE, "-B", "-c", "pass"],
            shell=False,
            stdin_payload=None,
            warmup=10,
            timed=100,
        )
        results["direct_python_dash_S_startup"] = _run_subprocess_bench(
            args=[PY_EXE, "-B", "-S", "-c", "pass"],
            shell=False,
            stdin_payload=None,
            warmup=10,
            timed=100,
        )
        # 5: Direct Python -S one-shot hook (without cmd /c)
        results["direct_python_dash_S_hook"] = _run_subprocess_bench(
            args=[PY_EXE, "-B", "-S", str(one_shot_hook)],
            shell=False,
            stdin_payload=stdin_obj,
            warmup=10,
            timed=100,
        )
        # 6: Windows cmd /c Python -S one-shot hook (actual Antigravity Windows shell path)
        cmd_hook_line = f'"{PY_EXE}" -B -S "{one_shot_hook}"'
        results["cmd_c_python_dash_S_hook"] = _run_subprocess_bench(
            args=cmd_hook_line,
            shell=True,
            stdin_payload=stdin_obj,
            warmup=10,
            timed=100,
        )
        # 7: Windows cmd /c Node.js if available
        node_bin = shutil.which("node")
        if node_bin:
            results["cmd_c_node_hook"] = _run_subprocess_bench(
                args='node -e "const fs=require(\'fs\');fs.readFileSync(0,\'utf8\');console.log(\'{}\')"',
                shell=True,
                stdin_payload=stdin_obj,
                warmup=10,
                timed=100,
            )

    prod_after = _sha256_file(PROD_HOOKS)
    assert prod_before == prod_after

    out_obj = {
        "schedule": {
            "in_process_and_daemon_ipc": {"warmup": 20, "timed": 500},
            "subprocess_benchmarks": {"warmup": 10, "timed": 100},
            "percentile_rule": "nearest_rank ceil(p * N) - 1",
            "timer": "time.perf_counter_ns",
            "individual_observations_preserved": True,
        },
        "environment": {
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python_exe": PY_EXE,
            "python_version": sys.version.split()[0],
            "node_path": shutil.which("node"),
            "prod_hooks_sha256_before": prod_before,
            "prod_hooks_sha256_after": prod_after,
            "sandbox_removed": True,
        },
        "benchmarks": results,
    }
    out_path = _SPRINT03_DIR / "sprint_03_latency_observations.json"
    out_path.write_text(json.dumps(out_obj, indent=2) + "\n", encoding="utf-8")

    summary_print = {
        k: {
            "timed_count": v["timed_count"],
            "nonzero_exit_count": v["nonzero_exit_count"],
            "cold_first_warmup_ms": v["cold_first_warmup_ms"],
            "p50_ms": v["p50_ms"],
            "p95_ms": v["p95_ms"],
            "p99_ms": v["p99_ms"],
            "max_ms": v["max_ms"],
        }
        for k, v in results.items()
    }
    print(json.dumps(summary_print, indent=2))
    return out_obj


if __name__ == "__main__":
    run_all_benchmarks()
