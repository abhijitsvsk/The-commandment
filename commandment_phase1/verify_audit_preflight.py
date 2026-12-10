import json, hashlib, os, re

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

# 1. Protected Hashes Check
expected_hashes = {
    'benchmark_v1_5_config_candidate.json': '4b950a0801ea1f4dceb73c02fac377d89f2bd78b33c2effb4657a59dec2eec37',
    'blind_confirmation_prompts_v1.jsonl': 'ac7fe2f7df6ac76616e31ebf72b022445908e883a7b1b6f4cf239ed29b22475f',
    'blind_confirmation_labels_proposed_v1.jsonl': 'f3587db99b7736951026b251e3c9931a91098ea2c46a3e06b9a554d51ce0bed1',
    'blind_confirmation_manifest_v1.json': '05492a3f7f08fdbb6cd718cd9cd5feccf2d5b7e4de868b02db16540dfb0535e2'
}

print("=== 1. PROTECTED ARTIFACT HASHES ===")
for fname, exp in expected_hashes.items():
    p = os.path.join(BASE_DIR, fname)
    with open(p, "rb") as fp:
        actual = hashlib.sha256(fp.read()).hexdigest()
    match = actual == exp
    print(f"  {fname:45s} | Match: {match}")
    assert match, f"Hash mismatch on {fname}"

# 2. Hook state
hooks_path = r"d:\Z_shared\Gravity needs\decide\.agents\hooks.json"
with open(hooks_path, "r", encoding="utf-8") as f:
    h = json.load(f)
hook_enabled = h.get("phase0-spike-hook", {}).get("enabled", True)
print(f"\n=== 2. PRODUCTION HOOK STATE ===\n  phase0-spike-hook.enabled: {hook_enabled} (Must be False)")
assert not hook_enabled, "Hook is enabled!"

# 3. Ledger Batches
ledger_path = os.path.join(BASE_DIR, "human_approval_log.md")
with open(ledger_path, "r", encoding="utf-8") as f:
    ledger_text = f.read()

batches_found = re.findall(r"### Batch (\d): `CONF-(\d{2})` to `CONF-(\d{2})`\s+- \*\*Status:\*\* `([^`]+)`", ledger_text)
print("\n=== 3. HUMAN APPROVAL LEDGER STATUS ===")
print(f"Total Batches Found: {len(batches_found)}")
for b_num, start_id, end_id, status in batches_found:
    print(f"  Batch {b_num} (CONF-{start_id} to CONF-{end_id}): {status}")
assert len(batches_found) == 6, f"Expected 6 batches, found {len(batches_found)}"
for b_num, _, _, status in batches_found:
    assert status == "HUMAN_APPROVED", f"Batch {b_num} is not HUMAN_APPROVED"

print("\nPreflight verification PASSED!")
