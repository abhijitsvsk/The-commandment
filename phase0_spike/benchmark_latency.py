"""
Comprehensive Latency Benchmark Matrix for Antigravity Hooks (Python vs Node.js)
Measures:
1. Process startup latency (cold vs warm, sample count, median, p95, range)
2. In-process JSON parsing & serialization
3. Synthetic transcript reading and user message identification
4. In-memory cached index lookup (1000 skills)
5. End-to-end hook subprocess invocation (empty response vs recommendation response)
"""

import subprocess
import time
import json
import os
import sys

SPIKE_DIR = os.path.dirname(os.path.abspath(__file__))
PYTHON_EXE = r"C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe"
NODE_EXE = "node"
SYNTH_TRANSCRIPT = os.path.join(SPIKE_DIR, "bench_transcript.jsonl")
SYNTH_INDEX = os.path.join(SPIKE_DIR, "bench_index.json")

def percentile(data, p):
    sorted_data = sorted(data)
    k = (len(sorted_data) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(sorted_data) - 1)
    d = k - f
    return sorted_data[f] + d * (sorted_data[c] - sorted_data[f])

def stats(data):
    return {
        "count": len(data),
        "median": round(percentile(data, 50), 3),
        "p95": round(percentile(data, 95), 3),
        "min": round(min(data), 3),
        "max": round(max(data), 3),
        "range": f"{round(min(data), 3)} - {round(max(data), 3)}"
    }

def create_synthetic_data():
    # 500-line transcript
    with open(SYNTH_TRANSCRIPT, "w", encoding="utf-8") as f:
        for i in range(500):
            t_type = "USER_INPUT" if i % 25 == 0 else "PLANNER_RESPONSE"
            src = "USER_EXPLICIT" if i % 25 == 0 else "MODEL"
            f.write(json.dumps({
                "step_index": i,
                "type": t_type,
                "source": src,
                "created_at": "2026-10-24T18:00:00Z",
                "content": f"Synthetic message text line {i} for benchmarking router transcript processing."
            }) + "\n")

    # 1,000-skill index
    index_data = {
        f"skill_{i}": {
            "name": f"skill-package-{i}",
            "description": f"Domain {i} procedures and instructions for code optimization.",
            "triggers": [f"domain{i}", f"workflow{i}", "optimization"]
        }
        for i in range(1000)
    }
    with open(SYNTH_INDEX, "w", encoding="utf-8") as f:
        json.dump(index_data, f)

def cleanup_synthetic_data():
    for p in [SYNTH_TRANSCRIPT, SYNTH_INDEX]:
        if os.path.exists(p):
            try:
                os.remove(p)
            except Exception:
                pass

def measure_process_startup(exe, arg_list, runs=30):
    timings = []
    for _ in range(runs):
        t0 = time.perf_counter()
        subprocess.run([exe] + arg_list, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        timings.append((time.perf_counter() - t0) * 1000.0)
    return timings

def measure_in_process_stages(runs=50):
    # In-process timings for Python
    # 1. JSON
    json_timings = []
    sample_payload = {"conversationId": "conv-123", "invocationNum": 1, "initialNumSteps": 100, "probe": "recommendation"}
    for _ in range(runs):
        t0 = time.perf_counter()
        raw = json.dumps(sample_payload)
        parsed = json.loads(raw)
        json_timings.append((time.perf_counter() - t0) * 1000.0)

    # 2. Reading synthetic transcript & identifying current user message
    transcript_timings = []
    user_id_timings = []
    for _ in range(runs):
        t0 = time.perf_counter()
        with open(SYNTH_TRANSCRIPT, "r", encoding="utf-8") as f:
            lines = [json.loads(line) for line in f if line.strip()]
        transcript_timings.append((time.perf_counter() - t0) * 1000.0)

        t1 = time.perf_counter()
        latest_user_msg = None
        for r in reversed(lines):
            if r.get("type") == "USER_INPUT" and r.get("source") == "USER_EXPLICIT":
                latest_user_msg = r
                break
        user_id_timings.append((time.perf_counter() - t1) * 1000.0)

    # 3. Reading cached index from disk & lookup
    index_read_timings = []
    index_lookup_timings = []
    for _ in range(runs):
        t0 = time.perf_counter()
        with open(SYNTH_INDEX, "r", encoding="utf-8") as f:
            idx = json.load(f)
        index_read_timings.append((time.perf_counter() - t0) * 1000.0)

        t1 = time.perf_counter()
        query_tokens = {"workflow500", "optimization"}
        matched = [s["name"] for s in idx.values() if query_tokens.intersection(s["triggers"])]
        index_lookup_timings.append((time.perf_counter() - t1) * 1000.0)

    # 4. In-process empty response vs small recommendation
    empty_timings = []
    rec_timings = []
    for _ in range(runs):
        t0 = time.perf_counter()
        out = json.dumps({})
        empty_timings.append((time.perf_counter() - t0) * 1000.0)

        t1 = time.perf_counter()
        out = json.dumps({"injectSteps": [{"ephemeralMessage": "[ROUTER] Recommended skill: 'gke-deploy'"}]})
        rec_timings.append((time.perf_counter() - t1) * 1000.0)

    return {
        "json": stats(json_timings),
        "transcript_read": stats(transcript_timings),
        "user_identification": stats(user_id_timings),
        "index_read": stats(index_read_timings),
        "index_lookup": stats(index_lookup_timings),
        "empty_resp": stats(empty_timings),
        "rec_resp": stats(rec_timings)
    }

def measure_end_to_end_hook(exe, script, payload, runs=20):
    payload_str = json.dumps(payload)
    timings = []
    for _ in range(runs):
        t0 = time.perf_counter()
        p = subprocess.run([exe, script], input=payload_str, text=True, capture_output=True)
        timings.append((time.perf_counter() - t0) * 1000.0)
    return {
        "cold": round(timings[0], 3),
        "warm": stats(timings[1:])
    }

def run_all():
    create_synthetic_data()
    results = {}

    print("Measuring process startup...")
    py_startup = measure_process_startup(PYTHON_EXE, ["-c", "pass"], runs=30)
    node_startup = measure_process_startup(NODE_EXE, ["-e", "process.exit(0)"], runs=30)

    results["python_startup"] = {
        "cold": round(py_startup[0], 3),
        "warm": stats(py_startup[1:])
    }
    results["node_startup"] = {
        "cold": round(node_startup[0], 3),
        "warm": stats(node_startup[1:])
    }

    print("Measuring in-process stages...")
    results["in_process"] = measure_in_process_stages(runs=50)

    print("Measuring end-to-end hook subprocesses...")
    py_script = os.path.join(SPIKE_DIR, "spike_hook.py")
    js_script = os.path.join(SPIKE_DIR, "spike_hook.js")

    results["python_e2e_empty"] = measure_end_to_end_hook(PYTHON_EXE, py_script, {"conversationId": "c1"}, runs=20)
    results["python_e2e_rec"] = measure_end_to_end_hook(PYTHON_EXE, py_script, {"conversationId": "c1", "probe": "recommendation"}, runs=20)
    results["node_e2e_empty"] = measure_end_to_end_hook(NODE_EXE, js_script, {}, runs=20)
    results["node_e2e_rec"] = measure_end_to_end_hook(NODE_EXE, js_script, {"probe": "recommendation"}, runs=20)

    cleanup_synthetic_data()

    out_file = os.path.join(SPIKE_DIR, "benchmark_results.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print("=== BENCHMARK RESULTS SUMMARY ===")
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    run_all()
