# Antigravity Phase 0 Integration Spike: Local Skill Router Verification

This disposable test package establishes empirical feasibility for integrating a local skill router with Google Antigravity hooks.

## Environment Summary

- **Antigravity Surface:** Antigravity 2.0 / Antigravity IDE (Language Server `hub-2.26.0`)
- **Python Interpreter:** `C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe` (Python 3.14.2, Standard Library only)
- **Active Workspace:** `d:\Z_shared\Gravity needs\decide`
- **Disposable Spike Directory:** `d:\Z_shared\Gravity needs\decide\phase0_spike`

## Files Included

1. `spike_hook.py`: Minimal, defensive Python hook script implementing `PreInvocation`, `PreToolUse`, `PostToolUse`, and isolated benchmarks.
2. `test_state.json`: State tracking file controlling active test probes.
3. `diagnostics.log`: Structured JSON diagnostic log file (no raw conversation or prompt content).
4. `probe_transcript.py`: Transcript analysis utility verifying turn boundaries and schema.
5. `README.md`: This manual and verification guide.

## How to Run the Probes

### 1. Run Probe E Performance & Robustness Benchmarks
```powershell
& "C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe" phase0_spike\spike_hook.py --benchmark
```

### 2. Run Transcript Structure Verification (Probe A)
```powershell
& "C:\Users\jithu\AppData\Local\Programs\Python\Python314\python.exe" phase0_spike\probe_transcript.py
```

### 3. Hook Activation (Workspace Scope)
Place `hooks.json` in `.agents/hooks.json` at the workspace root to hook directly into Antigravity lifecycle events.
