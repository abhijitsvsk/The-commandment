import hashlib
import json
import os

def get_sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

files_to_check = {
    'labels_dev_gold_v1.jsonl': 'c1a7f72cdd0ccbf16e8c7ec9ec95a50afd7b9cc0d519921b16b8ffd2198a2282',
    'labels_holdout_exploratory_v1.jsonl': '6c9df2b07487bb5eafe4769644ea980f040480de74870b3e84e2a591ae19b79a',
    'skill_inventory.json': '6722fedf3388695fe079d2ec5450bc9a168244ff86e30d98c769440e2a284107',
    'profiles.json': 'fd1001c1177741bc74e9bc61d3a38627ad03ce2b17c42645cac6fcd5ea198c1f',
    'prompts_dev.jsonl': '73fd2c8d3e61c169c465812df5025123630fd5a22d9179923fa2c130ed2b3517',
    'prompts_holdout.jsonl': '7e8c1a037138e2f528d4964d58bd46012b93e1e64c8fdecce83c833da694acd4',
    'dataset_manifest_v1.json': None,
    'retrieval_benchmark.py': None
}

base_dir = 'commandment_phase1'
print("=== SHA-256 Preflight Check ===")
preflight_ok = True
hashes = {}
for fname, expected_hash in files_to_check.items():
    fpath = os.path.join(base_dir, fname)
    if not os.path.exists(fpath):
        print(f"[MISSING] {fname}")
        preflight_ok = False
        continue
    h = get_sha256(fpath)
    hashes[fname] = h
    if expected_hash and h != expected_hash:
        print(f"[HASH MISMATCH] {fname}: expected {expected_hash}, got {h}")
        preflight_ok = False
    else:
        status = "VERIFIED" if expected_hash else "RECORDED"
        print(f"[{status}] {fname}: {h}")

# Check hooks.json
hook_path = '.agents/hooks.json'
if os.path.exists(hook_path):
    with open(hook_path, 'r', encoding='utf-8') as f:
        hook_data = json.load(f)
    print("\n=== Hook Probe Check ===")
    hooks = hook_data.get('hooks', {})
    for hname, hconfig in hooks.items():
        enabled = hconfig.get('enabled', False)
        print(f"Hook: {hname} | enabled = {enabled}")
        if 'phase0-spike-hook' in hname and enabled:
            print("[ALERT] phase0-spike-hook is ENABLED! Must be false.")
            preflight_ok = False
else:
    print(f"\n[INFO] {hook_path} not found.")

print(f"\nPreflight Status: {'OK' if preflight_ok else 'FAILED'}")
