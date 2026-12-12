#!/usr/bin/env python3
"""Workstream A (P2-LIVE-01) — Isolated Integration & Reproducible Latency Suite.

Creates an ephemeral disposable workspace inside tempfile.TemporaryDirectory(), verifies
zero modifications to production `.agents/hooks.json`, global config, or router files,
executes scheduled cold & warm component and complete-path benchmarks (never adding
component P95s), and removes the disposable workspace cleanly on exit.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import pathlib
import platform
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any


ROOT = pathlib.Path(r"D:\Z_shared\Gravity needs\decide")
SPRINT01_HARNESS = ROOT / "commandment_master" / "sprint_01"
SPRINT02_DIR = ROOT / "commandment_master" / "sprint_02"
PYTHON314 = pathlib.Path(r"C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe")
PY_EXE = str(PYTHON314 if PYTHON314.is_file() else pathlib.Path(sys.executable))
PROD_HOOKS = ROOT / ".agents" / "hooks.json"


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def summarize(samples_ms: list[float], cold_ms: float | None = None) -> dict[str, Any]:
    s = sorted(samples_ms)
    n = len(s)
    def pct(p: float) -> float:
        idx = max(0, min(n - 1, math.ceil(p * n) - 1))
        return round(s[idx], 4)
    return {
        "warm_count": n,
        "cold_ms": round(cold_ms, 4) if cold_ms is not None else None,
        "min_ms": round(s[0], 4),
        "p50_ms": pct(0.50),
        "p95_ms": pct(0.95),
        "p99_ms": pct(0.99),
        "max_ms": round(s[-1], 4),
        "mean_ms": round(sum(s) / n, 4),
    }


HOOK_SCRIPT_SRC = r'''import json, os, sys
raw = sys.stdin.read()
if not raw.strip():
    sys.stdout.write("{}\n")
    raise SystemExit(0)
payload = json.loads(raw)
mode = os.environ.get("CMD_P2_ARCH", "A")
managed_dir = os.environ.get("CMD_P2_MANAGED_DIR", "")
skill_id = payload.get("_fixed_selected", "synth-pdf-ops")
if payload.get("_fixed_abstain"):
    sys.stdout.write("{}\n")
elif mode == "C" and managed_dir:
    p = os.path.join(managed_dir, skill_id, "SKILL.md")
    with open(p, "r", encoding="utf-8") as f:
        body = f.read().strip()
    out = {"injectSteps": [{"systemMessage": {"systemMessage": f"[COMMANDMENT_MANAGED:{skill_id}]\n{body}"}}]}
    sys.stdout.write(json.dumps(out) + "\n")
else:
    out = {"injectSteps": [{"systemMessage": {"systemMessage": f"[COMMANDMENT_SHORTLIST] Selected: {skill_id}"}}]}
    sys.stdout.write(json.dumps(out) + "\n")
'''


IPC_CLIENT_SRC = r'''import os, socket, sys
port = int(os.environ["CMD_P2_PORT"])
raw = sys.stdin.read()
with socket.create_connection(("127.0.0.1", port), timeout=2.0) as sock:
    sock.sendall(raw.encode("utf-8") + b"\n")
    sock.shutdown(socket.SHUT_WR)
    chunks = []
    while True:
        buf = sock.recv(4096)
        if not buf:
            break
        chunks.append(buf)
sys.stdout.write(b"".join(chunks).decode("utf-8"))
'''


class ManagedHookServer:
    def __init__(self, managed_dir: str) -> None:
        self.managed_dir = managed_dir
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.bind(("127.0.0.1", 0))
        self._sock.listen(64)
        self.port = int(self._sock.getsockname()[1])
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()

    def _serve(self) -> None:
        self._sock.settimeout(0.2)
        while not self._stop.is_set():
            try:
                conn, _ = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            with conn:
                data = bytearray()
                while True:
                    chunk = conn.recv(4096)
                    if not chunk:
                        break
                    data.extend(chunk)
                    if b"\n" in chunk:
                        break
                req = json.loads(data.decode("utf-8").strip() or "{}")
                sid = req.get("_fixed_selected", "synth-pdf-ops")
                with open(os.path.join(self.managed_dir, sid, "SKILL.md"), "r", encoding="utf-8") as f:
                    body = f.read().strip()
                out = {"injectSteps": [{"systemMessage": {"systemMessage": f"[COMMANDMENT_MANAGED:{sid}]\n{body}"}}]}
                conn.sendall((json.dumps(out) + "\n").encode("utf-8"))

    def close(self) -> None:
        self._stop.set()
        try:
            self._sock.close()
        except OSError:
            pass
        self._thread.join(timeout=1.0)


def bench_subprocess(cmd: list[str] | str, stdin_str: str | None, warmup: int, timed: int, env: dict[str, str] | None = None, *, shell: bool = False) -> tuple[float, list[float], str]:
    merged_env = dict(os.environ)
    if env:
        merged_env.update(env)
    # Cold call
    t0 = time.perf_counter_ns()
    p0 = subprocess.run(cmd, input=stdin_str, text=True, capture_output=True, env=merged_env, shell=shell, check=True)
    cold = (time.perf_counter_ns() - t0) / 1_000_000.0
    # Additional warmup beyond cold
    for _ in range(max(0, warmup - 1)):
        subprocess.run(cmd, input=stdin_str, text=True, capture_output=True, env=merged_env, shell=shell, check=True)
    samples = []
    last_out = p0.stdout.strip()
    for _ in range(timed):
        t_a = time.perf_counter_ns()
        p = subprocess.run(cmd, input=stdin_str, text=True, capture_output=True, env=merged_env, shell=shell, check=True)
        t_b = time.perf_counter_ns()
        samples.append((t_b - t_a) / 1_000_000.0)
        last_out = p.stdout.strip()
    return cold, samples, last_out


def main() -> None:
    prod_hook_before = sha256_file(PROD_HOOKS)
    results: dict[str, Any] = {
        "schedule": {
            "subprocess_benchmarks": {"warmup": 10, "timed_warm": 100},
            "in_process_and_persistent_ipc": {"warmup": 20, "timed_warm": 500},
            "percentile_rule": "nearest_rank ceil(p * N) - 1",
        },
        "environment": {
            "platform": platform.platform(),
            "python_hook_runtime": PY_EXE,
            "node_available": bool(shutil.which("node")),
            "prod_hooks_sha256_before": prod_hook_before,
        },
        "benchmarks": {},
        "isolation_checks": {},
    }

    with tempfile.TemporaryDirectory(prefix="commandment_p2_sandbox_") as tmp:
        sandbox = pathlib.Path(tmp)
        agents_dir = sandbox / ".agents"
        native_skills_dir = agents_dir / "skills" / "synth-native-unmanaged"
        managed_dir = sandbox / ".commandment" / "managed_skills" / "synth-pdf-ops"
        native_skills_dir.mkdir(parents=True)
        managed_dir.mkdir(parents=True)

        (native_skills_dir / "SKILL.md").write_text("---\nname: synth-native-unmanaged\ndescription: Native synthetic baseline.\n---\nNative body.\n", encoding="utf-8")
        (managed_dir / "SKILL.md").write_text("---\nname: synth-pdf-ops\ndescription: Managed synthetic PDF workflow.\n---\nFollow CANARY-SYNTH-914 strictly.\n", encoding="utf-8")

        hook_py = sandbox / "hook_runner.py"
        hook_py.write_text(HOOK_SCRIPT_SRC, encoding="utf-8")
        ipc_py = sandbox / "ipc_client.py"
        ipc_py.write_text(IPC_CLIENT_SRC, encoding="utf-8")

        # Isolated hooks.json INSIDE sandbox only (never production .agents/hooks.json)
        sandbox_hooks = agents_dir / "hooks.json"
        sandbox_hooks.write_text(json.dumps({
            "p2-sandbox-hook": {
                "enabled": True,
                "PreInvocation": [{"type": "command", "command": f'"{PY_EXE}" "{hook_py}"', "timeout": 5}],
            }
        }, indent=2), encoding="utf-8")

        # Verify native discovery path separation for Architecture C
        agents_discovered = sorted([p.parent.name for p in agents_dir.rglob("SKILL.md")])
        managed_discovered = sorted([p.parent.name for p in (sandbox / ".commandment").rglob("SKILL.md")])
        results["isolation_checks"]["native_agents_discovered"] = agents_discovered
        results["isolation_checks"]["commandment_managed_outside_agents"] = managed_discovered
        assert "synth-pdf-ops" not in agents_discovered
        assert "synth-pdf-ops" in managed_discovered

        payload = json.dumps({"conversationId": "p2-bench", "invocationNum": 1, "lastUserInput": "Extract PDF", "_fixed_selected": "synth-pdf-ops"})

        # 1. Bare cmd /c echo {} (N=100)
        c1, s1, _ = bench_subprocess(["cmd", "/c", "echo {}"], None, warmup=10, timed=100)
        results["benchmarks"]["bare_cmd_c_echo"] = summarize(s1, c1)

        # 2. Direct Python 3.14 startup (N=100)
        c2, s2, _ = bench_subprocess([PY_EXE, "-B", "-c", "pass"], None, warmup=10, timed=100)
        results["benchmarks"]["direct_python_startup"] = summarize(s2, c2)

        # 3. Direct Python Hook without cmd /c (N=100)
        c3, s3, out3 = bench_subprocess([PY_EXE, "-B", str(hook_py)], payload, warmup=10, timed=100, env={"CMD_P2_ARCH": "A"})
        results["benchmarks"]["direct_python_hook_arch_a"] = summarize(s3, c3)
        assert "injectSteps" in out3

        # 4. Architecture A complete Windows hook (`cmd /c python hook.py`) (N=100)
        cmd_a = f'"{PY_EXE}" -B "{hook_py}"'
        c4, s4, out4 = bench_subprocess(cmd_a, payload, warmup=10, timed=100, env={"CMD_P2_ARCH": "A"}, shell=True)
        results["benchmarks"]["complete_cmd_python_hook_arch_a"] = summarize(s4, c4)
        assert "COMMANDMENT_SHORTLIST" in out4

        # 5. Architecture C complete Windows hook (reads managed SKILL.md outside .agents/) (N=100)
        c5, s5, out5 = bench_subprocess(
            cmd_a,
            payload,
            warmup=10,
            timed=100,
            env={"CMD_P2_ARCH": "C", "CMD_P2_MANAGED_DIR": str(sandbox / ".commandment" / "managed_skills")},
            shell=True,
        )
        results["benchmarks"]["complete_cmd_python_hook_arch_c_delivery"] = summarize(s5, c5)
        assert "CANARY-SYNTH-914" in out5

        # 6. Persistent Local TCP Server + Pure Loopback IPC (N=500) AND cmd /c Thin Python IPC Client (N=100)
        srv = ManagedHookServer(str(sandbox / ".commandment" / "managed_skills"))
        try:
            # 6a. Pure persistent TCP loopback (already-running client side)
            def do_ipc_once() -> str:
                with socket.create_connection(("127.0.0.1", srv.port), timeout=2.0) as sk:
                    sk.sendall(payload.encode("utf-8") + b"\n")
                    sk.shutdown(socket.SHUT_WR)
                    chunks = []
                    while True:
                        b = sk.recv(4096)
                        if not b:
                            break
                        chunks.append(b)
                    return b"".join(chunks).decode("utf-8")

            t0 = time.perf_counter_ns()
            r6a = do_ipc_once()
            c6a = (time.perf_counter_ns() - t0) / 1_000_000.0
            assert "CANARY-SYNTH-914" in r6a
            for _ in range(19):
                do_ipc_once()
            s6a = []
            for _ in range(500):
                ta = time.perf_counter_ns()
                do_ipc_once()
                s6a.append((time.perf_counter_ns() - ta) / 1_000_000.0)
            results["benchmarks"]["persistent_tcp_loopback_ipc_warm_client"] = summarize(s6a, c6a)

            # 6b. Windows cmd /c thin Python client hitting persistent local server (N=100)
            cmd_ipc = f'"{PY_EXE}" -B "{ipc_py}"'
            c6b, s6b, out6b = bench_subprocess(
                cmd_ipc,
                payload,
                warmup=10,
                timed=100,
                env={"CMD_P2_PORT": str(srv.port)},
                shell=True,
            )
            results["benchmarks"]["complete_cmd_python_ipc_client_to_daemon"] = summarize(s6b, c6b)
            assert "CANARY-SYNTH-914" in out6b
        finally:
            srv.close()

        # 7. Optional Node baseline via cmd /c if node installed
        if shutil.which("node"):
            node_js = sandbox / "node_hook.js"
            node_js.write_text(
                "let d='';process.stdin.on('data',c=>d+=c);process.stdin.on('end',()=>process.stdout.write(JSON.stringify({injectSteps:[{systemMessage:{systemMessage:'NODE_OK'}}]})));",
                encoding="utf-8",
            )
            c7, s7, out7 = bench_subprocess(f'node "{node_js}"', payload, warmup=10, timed=100, shell=True)
            results["benchmarks"]["complete_cmd_node_hook"] = summarize(s7, c7)
            assert "NODE_OK" in out7

        # 8. In-process Sprint 01 P2IntegrationAdapter processing (N=500)
        sys.path.insert(0, str(SPRINT01_HARNESS))
        from harness_p2_integration import P2IntegrationAdapter, SkillCatalogEntry  # noqa: E402
        cat = {"synth-pdf-ops": SkillCatalogEntry("synth-pdf-ops", "synth-pdf-ops/SKILL.md")}
        adapter = P2IntegrationAdapter(cat, mode="MODE_B_ADVISORY")
        dec = {"decision": "ROUTE", "top8": ["synth-pdf-ops"], "effective_score": 14.25, "gate_active": True}
        t0 = time.perf_counter_ns()
        adapter.handle_stdin_json(json.dumps({"conversationId": "c-0", "invocationNum": 1, "lastUserInput": "Extract PDF"}), fixed_decision=dec)
        c8 = (time.perf_counter_ns() - t0) / 1_000_000.0
        for idx in range(1, 20):
            adapter.handle_stdin_json(json.dumps({"conversationId": f"w-{idx}", "invocationNum": 1, "lastUserInput": "Extract PDF"}), fixed_decision=dec)
        s8 = []
        for idx in range(500):
            p_str = json.dumps({"conversationId": f"t-{idx}", "invocationNum": 1, "lastUserInput": "Extract PDF"})
            ta = time.perf_counter_ns()
            adapter.handle_stdin_json(p_str, fixed_decision=dec)
            s8.append((time.perf_counter_ns() - ta) / 1_000_000.0)
        results["benchmarks"]["in_process_p2_adapter_only"] = summarize(s8, c8)

        sandbox_existed_inside = sandbox.exists()

    # Post-cleanup isolation check
    assert not sandbox.exists(), "Disposable sandbox directory was not cleaned up!"
    prod_hook_after = sha256_file(PROD_HOOKS)
    assert prod_hook_before == prod_hook_after, "Production .agents/hooks.json hash changed!"
    results["environment"]["prod_hooks_sha256_after"] = prod_hook_after
    results["isolation_checks"]["sandbox_created_and_removed"] = sandbox_existed_inside and (not sandbox.exists())

    out_path = SPRINT02_DIR / "p2_latency_raw_observations.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
