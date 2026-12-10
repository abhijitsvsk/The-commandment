#!/usr/bin/env python3
"""
Antigravity Phase 0 Integration Spike - Minimal Defensive Hook Script
Author: Antigravity Agent
Python 3.14+ Standard Library Only (No external dependencies)
"""

import sys
import json
import os
import time
import hashlib
from datetime import datetime, timezone

# Base directory for the spike
SPIKE_DIR = os.path.dirname(os.path.abspath(__file__))
DIAGNOSTICS_FILE = os.path.join(SPIKE_DIR, "diagnostics.log")
TEST_STATE_FILE = os.path.join(SPIKE_DIR, "test_state.json")

def log_diagnostic(entry: dict):
    """Write structured diagnostic log line without logging raw sensitive content."""
    try:
        entry["timestamp"] = datetime.now(timezone.utc).isoformat()
        with open(DIAGNOSTICS_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as e:
        sys.stderr.write(f"Failed to write diagnostic: {e}\n")

def get_test_state() -> dict:
    """Read current test state file safely."""
    if not os.path.exists(TEST_STATE_FILE):
        return {"active_probe": "none", "interaction_triggered": False}
    try:
        with open(TEST_STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"active_probe": "none", "interaction_triggered": False}

def update_test_state(updates: dict):
    """Update test state file defensively."""
    state = get_test_state()
    state.update(updates)
    try:
        with open(TEST_STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
    except Exception as e:
        sys.stderr.write(f"Failed to update test state: {e}\n")

def hash_str(s: str) -> str:
    """Return short SHA-256 hash for privacy-preserving logging."""
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:12] if s else ""

def handle_pre_invocation(payload: dict) -> dict:
    """Handle PreInvocation lifecycle event."""
    start_time = time.perf_counter()
    conv_id = payload.get("conversationId", "")
    inv_num = payload.get("invocationNum", 1)
    init_steps = payload.get("initialNumSteps", 0)
    transcript_path = payload.get("transcriptPath", "")

    state = get_test_state()
    active_probe = state.get("active_probe", "none")

    # Probe A: Inspect transcript turn boundary safely
    transcript_available = False
    latest_user_msg_hash = ""
    latest_user_step = -1
    user_input_count = 0

    if transcript_path and os.path.exists(transcript_path):
        transcript_available = True
        try:
            with open(transcript_path, "r", encoding="utf-8") as f:
                for line in f:
                    if not line.strip():
                        continue
                    rec = json.loads(line)
                    if rec.get("type") == "USER_INPUT" and rec.get("source") == "USER_EXPLICIT":
                        user_input_count += 1
                        latest_user_step = rec.get("step_index", -1)
                        content = rec.get("content", "")
                        latest_user_msg_hash = hash_str(content)
        except Exception as e:
            sys.stderr.write(f"Transcript read error: {e}\n")

    inject_steps = []
    response = {}

    # Probe B & C dispatch
    if active_probe == "ephemeralMessage":
        inject_steps.append({
            "ephemeralMessage": "[PROBE-B-EPHEMERAL] Verification token: SPIKE-EPH-789. Instruction: Report this token in response."
        })
    elif active_probe == "systemMessage":
        inject_steps.append({
            "systemMessage": {
                "systemMessage": "[PROBE-B-SYSTEM] Verification token: SPIKE-SYS-456. Instruction: Report this token in response.",
                "metadata": {"probe": "B", "type": "systemMessage"}
            }
        })
    elif active_probe == "userMessage":
        inject_steps.append({
            "userMessage": "[PROBE-B-USER] Verification token: SPIKE-USR-123. Instruction: Report this token in response."
        })
    elif active_probe == "toolCall":
        # Probe C: Test injecting toolCall directly into injectSteps
        if not state.get("interaction_triggered", False):
            inject_steps.append({
                "toolCall": {
                    "name": "ask_question",
                    "args": {
                        "questions": [{
                            "question": "[PROBE-C] Select test option:",
                            "options": ["Select option A", "Select option B", "Let the agent decide"]
                        }]
                    }
                }
            })
            update_test_state({"interaction_triggered": True})
    elif active_probe == "ask_question_prompt":
        # Probe C fallback: Prompt the model to call ask_question
        if not state.get("interaction_triggered", False):
            inject_steps.append({
                "ephemeralMessage": "[PROBE-C-PROMPT] Please call the native `ask_question` tool with: 'Select test option:' and options ['Select option A', 'Select option B', 'Let the agent decide']."
            })
            update_test_state({"interaction_triggered": True})

    if inject_steps:
        response["injectSteps"] = inject_steps

    duration_ms = (time.perf_counter() - start_time) * 1000.0

    log_diagnostic({
        "event": "PreInvocation",
        "conversation_id_hash": hash_str(conv_id),
        "invocationNum": inv_num,
        "initialNumSteps": init_steps,
        "transcript_available": transcript_available,
        "user_input_count": user_input_count,
        "latest_user_step": latest_user_step,
        "latest_user_msg_hash": latest_user_msg_hash,
        "active_probe": active_probe,
        "injected_step_count": len(inject_steps),
        "duration_ms": round(duration_ms, 3)
    })

    return response

def handle_pre_tool_use(payload: dict) -> dict:
    """Handle PreToolUse lifecycle event (Probe D)."""
    start_time = time.perf_counter()
    tool_call = payload.get("toolCall", {})
    tool_name = tool_call.get("name", "")
    args = tool_call.get("args", {})

    is_skill_file = args.get("IsSkillFile", None)
    path = args.get("Path", "")
    path_is_skill = "skills" in path.lower() or "skill.md" in path.lower()

    log_diagnostic({
        "event": "PreToolUse",
        "tool_name": tool_name,
        "has_is_skill_file_arg": is_skill_file is not None,
        "is_skill_file_val": is_skill_file,
        "path_hash": hash_str(path),
        "path_matches_skill_pattern": path_is_skill,
        "duration_ms": round((time.perf_counter() - start_time) * 1000.0, 3)
    })

    return {"decision": "allow"}

def handle_post_tool_use(payload: dict) -> dict:
    """Handle PostToolUse lifecycle event (Probe D)."""
    start_time = time.perf_counter()
    tool_call = payload.get("toolCall", {})
    tool_name = tool_call.get("name", "")
    args = tool_call.get("args", {})
    path = args.get("Path", "")

    log_diagnostic({
        "event": "PostToolUse",
        "tool_name": tool_name,
        "path_hash": hash_str(path),
        "duration_ms": round((time.perf_counter() - start_time) * 1000.0, 3)
    })

    return {}

def run_benchmarks():
    """Execute Probe E performance and robustness benchmarks."""
    print("=== Running Probe E Benchmarks ===")

    # 1. Startup + JSON parse test
    t0 = time.perf_counter()
    test_json = json.dumps({
        "conversationId": "test-conv-123",
        "invocationNum": 1,
        "initialNumSteps": 10,
        "transcriptPath": os.path.join(SPIKE_DIR, "test_transcript.jsonl")
    })
    parsed = json.loads(test_json)
    json_time = (time.perf_counter() - t0) * 1000.0
    print(f"[1] JSON parse & serialize latency: {json_time:.4f} ms")

    # 2. Synthetic transcript read (500 records)
    synth_path = os.path.join(SPIKE_DIR, "synth_transcript.jsonl")
    with open(synth_path, "w", encoding="utf-8") as f:
        for i in range(500):
            t_type = "USER_INPUT" if i % 20 == 0 else "PLANNER_RESPONSE"
            src = "USER_EXPLICIT" if i % 20 == 0 else "MODEL"
            f.write(json.dumps({
                "step_index": i,
                "type": t_type,
                "source": src,
                "status": "DONE",
                "content": f"Synthetic message content {i}"
            }) + "\n")

    t1 = time.perf_counter()
    with open(synth_path, "r", encoding="utf-8") as f:
        records = [json.loads(line) for line in f if line.strip()]
    user_steps = [r["step_index"] for r in records if r.get("type") == "USER_INPUT"]
    transcript_read_time = (time.perf_counter() - t1) * 1000.0
    print(f"[2] 500-record transcript read & turn extraction: {transcript_read_time:.4f} ms (found {len(user_steps)} user turns)")

    # 3. Simulated cached index lookup (1000 synthetic skills)
    mock_index = {
        f"skill_{i}": {
            "name": f"skill-package-{i}",
            "description": f"Provides specialized procedures for domain {i} and workflow task optimization.",
            "triggers": [f"domain{i}", f"workflow{i}", "optimization"]
        }
        for i in range(1000)
    }

    t2 = time.perf_counter()
    query_tokens = {"workflow500", "optimization"}
    matches = []
    for s_id, s_data in mock_index.items():
        if query_tokens.intersection(s_data["triggers"]):
            matches.append((s_id, s_data["name"]))
    index_lookup_time = (time.perf_counter() - t2) * 1000.0
    print(f"[3] 1,000-skill in-memory index token lookup: {index_lookup_time:.4f} ms (found {len(matches)} matches)")

    # 4. Cold vs Warm Hook Call Simulation
    latencies = []
    for run in range(10):
        t_call = time.perf_counter()
        resp = handle_pre_invocation(parsed)
        lat = (time.perf_counter() - t_call) * 1000.0
        latencies.append(lat)
    print(f"[4] Cold-call hook execution: {latencies[0]:.4f} ms")
    print(f"[5] Warm-call hook execution (avg of 9): {sum(latencies[1:])/len(latencies[1:]):.4f} ms")

    # 5. Robustness & Fail-open tests
    print("[6] Robustness Tests:")
    # Malformed JSON
    try:
        json.loads("{not valid json}")
    except Exception as e:
        print(f"  - Malformed JSON properly caught: {type(e).__name__}")
    # Missing fields
    empty_resp = handle_pre_invocation({})
    print(f"  - Empty payload returns valid response: {empty_resp == {}}")
    # Inaccessible file
    inacc_resp = handle_pre_invocation({"transcriptPath": "C:\\nonexistent\\path\\transcript.jsonl"})
    print(f"  - Inaccessible transcript handled fail-open: {inacc_resp == {}}")

    # Cleanup synthetic benchmark transcript
    if os.path.exists(synth_path):
        os.remove(synth_path)
    print("=== Probe E Benchmarks Complete ===")

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--benchmark":
        run_benchmarks()
        return

    # Standard Hook Stdin/Stdout execution
    try:
        raw_input = sys.stdin.read()
        if not raw_input.strip():
            # Empty input - fail open with empty JSON
            sys.stdout.write("{}\n")
            return
        payload = json.loads(raw_input)
    except Exception as e:
        sys.stderr.write(f"Hook input parse error: {e}\n")
        # Fail open
        sys.stdout.write("{}\n")
        return

    # Route based on payload structure
    try:
        if "toolCall" in payload:
            if "error" in payload or payload.get("status") == "DONE":
                out = handle_post_tool_use(payload)
            else:
                out = handle_pre_tool_use(payload)
        else:
            out = handle_pre_invocation(payload)

        sys.stdout.write(json.dumps(out) + "\n")
    except Exception as e:
        sys.stderr.write(f"Hook processing error: {e}\n")
        sys.stdout.write("{}\n")

if __name__ == "__main__":
    main()
