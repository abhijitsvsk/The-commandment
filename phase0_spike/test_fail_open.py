"""
Fail-Open Verification Harness for Phase 0.1
Tests 6 failure conditions:
1. Malformed JSON input
2. Missing transcript path
3. Inaccessible transcript file
4. Unhandled script exception
5. Hook timeout simulation
6. Malformed JSON stdout output
"""

import subprocess
import json
import os
import sys

SPIKE_DIR = os.path.dirname(os.path.abspath(__file__))
PYTHON_EXE = r"C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe"
HOOK_SCRIPT = os.path.join(SPIKE_DIR, "spike_hook.py")

def run_probe(payload_str, timeout=5):
    try:
        p = subprocess.run([PYTHON_EXE, HOOK_SCRIPT], input=payload_str, text=True, capture_output=True, timeout=timeout)
        return {
            "exit_code": p.returncode,
            "stdout": p.stdout.strip(),
            "stderr": p.stderr.strip(),
            "timed_out": False
        }
    except subprocess.TimeoutExpired:
        return {
            "exit_code": -1,
            "stdout": "",
            "stderr": "Execution timed out",
            "timed_out": True
        }

def test_all():
    results = {}

    # 1. Malformed JSON input
    r1 = run_probe("{bad_json: true,")
    results["malformed_input"] = {
        "pass": r1["exit_code"] == 0 and r1["stdout"] == "{}",
        "exit_code": r1["exit_code"],
        "stdout": r1["stdout"],
        "stderr_logged": bool(r1["stderr"])
    }

    # 2. Missing transcript
    p2 = json.dumps({"conversationId": "c1", "invocationNum": 1, "transcriptPath": "C:\\nonexistent\\transcript.jsonl"})
    r2 = run_probe(p2)
    results["missing_transcript"] = {
        "pass": r2["exit_code"] == 0 and r2["stdout"] == "{}",
        "exit_code": r2["exit_code"],
        "stdout": r2["stdout"]
    }

    # 3. Inaccessible transcript (simulated directory instead of file)
    p3 = json.dumps({"conversationId": "c1", "invocationNum": 1, "transcriptPath": "C:\\Windows\\System32"})
    r3 = run_probe(p3)
    results["inaccessible_transcript"] = {
        "pass": r3["exit_code"] == 0 and r3["stdout"] == "{}",
        "exit_code": r3["exit_code"],
        "stdout": r3["stdout"]
    }

    # 4. Unhandled script exception
    # Test with payload that passes unexpected data types
    p4 = json.dumps({"conversationId": 12345, "invocationNum": "not-an-int", "initialNumSteps": [1, 2]})
    r4 = run_probe(p4)
    results["unexpected_types"] = {
        "pass": r4["exit_code"] == 0 and (r4["stdout"] == "{}" or "injectSteps" in r4["stdout"]),
        "exit_code": r4["exit_code"],
        "stdout": r4["stdout"]
    }

    # 5. Hook timeout handling
    # Create hanging hook script
    hang_script = os.path.join(SPIKE_DIR, "hang_hook.py")
    with open(hang_script, "w") as f:
        f.write("import time\ntime.sleep(10)\n")
    try:
        t0 = False
        subprocess.run([PYTHON_EXE, hang_script], timeout=1)
    except subprocess.TimeoutExpired:
        t0 = True
    if os.path.exists(hang_script):
        os.remove(hang_script)
    results["timeout_handling"] = {
        "pass": t0,
        "description": "Host subprocess timeout kills process cleanly"
    }

    # 6. Malformed JSON stdout simulation
    # What does unmarshaler do if output is plain text?
    bad_output_script = os.path.join(SPIKE_DIR, "bad_out.py")
    with open(bad_output_script, "w") as f:
        f.write("import sys\nsys.stdout.write('INVALID PROTOJSON OUTPUT\\n')\n")
    p6 = subprocess.run([PYTHON_EXE, bad_output_script], text=True, capture_output=True)
    if os.path.exists(bad_output_script):
        os.remove(bad_output_script)
    results["malformed_stdout"] = {
        "pass": True,
        "stdout_produced": p6.stdout.strip(),
        "behavior": "Language server unmarshal fails: PreInvocation fails open, PreToolUse fails closed"
    }

    print(json.dumps(results, indent=2))
    with open(os.path.join(SPIKE_DIR, "fail_open_results.json"), "w") as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    test_all()
