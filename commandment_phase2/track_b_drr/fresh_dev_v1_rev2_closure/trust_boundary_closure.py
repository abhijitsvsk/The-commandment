"""Isolated Dataset Sealing & Evaluation Trust-Boundary Closure Module (FDEV-R2-01..03).

Strictly self-contained Python stdlib module addressing:
- FDEV-R2-01: Separates structure_valid, integrity_verified, seal_verified, and
  evaluation_authorized. Requires an external human-controlled trust anchor outside the
  candidate dataset directory/manifest; binds seal approval to exact artifact hashes +
  screening evidence; binds evaluation authorization separately to the sealed dataset AND
  approved experimental matrix/configuration.
- FDEV-R2-02: Requires complete screening across ALL 4 canonical historical development
  files OR a separately trusted human waiver inside the external seal trust anchor (never
  honoring executed=false inside an untrusted candidate manifest).
- FDEV-R2-03: Reconciles authorization semantics cleanly (external trust-anchor SHA-256
  pins + optional HMAC verification without PKI overclaiming), blocks synthetic approvals
  from ever granting real seal/evaluation authorization, and verifies declared disposition
  trigram similarity against freshly recomputed Jaccard similarity at 1e-6 precision.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
from pathlib import Path
import re
from typing import Any


REQUIRED_HISTORICAL_FILES: frozenset[str] = frozenset({
    "phase2_tuning_prompts_frozen_v1.jsonl",
    "development_diagnostic_prompts_v1.jsonl",
    "development_diagnostic_prompts_v2.jsonl",
    "development_validation_prompts_v1.jsonl",
})

RESTRICTED_PATH_TOKENS: tuple[str, ...] = (
    "confirmation",
    "writex",
    "dev_extension",
    "blind",
    "quarantine",
)

HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
ACTOR_ID_RE = re.compile(r"^[A-Za-z0-9_.\-]{3,64}$")


def strict_json_loads(raw: str) -> Any:
    """Reject duplicate JSON keys deterministically (CONS-01)."""

    def _no_dup(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"Duplicate JSON key rejected: {k!r}")
            out[k] = v
        return out

    return json.loads(raw, object_pairs_hook=_no_dup)


def strict_json_load_file(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return strict_json_loads(f.read())


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest().lower()


def normalize_text_exact(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def char_trigrams(text: str) -> set[str]:
    norm = normalize_text_exact(text)
    if len(norm) < 3:
        return {norm} if norm else set()
    return {norm[i : i + 3] for i in range(len(norm) - 2)}


def trigram_jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def check_no_symlinks_and_safe_path(path_str: str, label: str, *, block_restricted: bool = False) -> str:
    p = Path(path_str)
    if ".." in p.parts:
        raise PermissionError(f"{label}: path traversal '..' forbidden ({path_str})")
    if block_restricted:
        low = path_str.lower()
        for tok in RESTRICTED_PATH_TOKENS:
            if tok in low:
                raise PermissionError(f"{label}: restricted path token {tok!r} forbidden ({path_str})")
    # Check existing path and parent symlinks
    cur = Path(os.path.abspath(path_str))
    for anc in (cur, *cur.parents):
        if anc.exists() and anc.is_symlink():
            raise PermissionError(f"{label}: symlink forbidden at {anc}")
    return os.path.realpath(path_str)


def compute_canonical_hmac(payload_without_mac: dict[str, Any], secret_bytes: bytes) -> str:
    """Compute canonical UTF-8 JSON HMAC-SHA256 tag for external test/trust-anchor checks."""
    canon = json.dumps(payload_without_mac, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hmac.new(secret_bytes, canon, hashlib.sha256).hexdigest().lower()


def _verify_trust_anchor_integrity(
    rec: dict[str, Any],
    *,
    anchor_real_path: str,
    candidate_dir_real: str,
    trusted_receipt_sha256: str | None,
    hmac_key: bytes | None,
    enforce_production_trust: bool,
) -> list[str]:
    """Verify receipt sits outside candidate tree, matches external SHA-256 pin/HMAC, and is non-synthetic."""
    errs: list[str] = []
    # Trust anchor MUST NOT live inside the candidate dataset directory tree
    try:
        if os.path.commonpath([candidate_dir_real, anchor_real_path]) == candidate_dir_real:
            errs.append(
                "Trust boundary violation: approval record resides inside candidate dataset directory"
            )
    except ValueError:
        pass  # Different Windows drive letters are disjoint -> safe outside candidate dir

    got_sha = sha256_file(anchor_real_path)
    if trusted_receipt_sha256 is not None:
        if not HEX64_RE.match(trusted_receipt_sha256):
            errs.append("External trusted_receipt_sha256 pin must be 64-hex lowercase")
        elif got_sha != trusted_receipt_sha256:
            errs.append(f"Trust anchor SHA-256 mismatch: {got_sha} != {trusted_receipt_sha256}")

    if hmac_key is not None:
        tag = rec.get("hmac_sha256")
        if not isinstance(tag, str) or not HEX64_RE.match(tag):
            errs.append("Trust anchor missing valid hmac_sha256 tag")
        else:
            body = {k: v for k, v in rec.items() if k != "hmac_sha256"}
            expected_tag = compute_canonical_hmac(body, hmac_key)
            if not hmac.compare_digest(tag, expected_tag):
                errs.append("Trust anchor HMAC-SHA256 verification failed")
    elif trusted_receipt_sha256 is None:
        errs.append("Trust anchor requires external trusted_receipt_sha256 pin or hmac_key")

    trust_domain = rec.get("trust_domain")
    if enforce_production_trust and trust_domain != "PRODUCTION_HUMAN_TRUST_ANCHOR":
        errs.append(
            f"Synthetic or non-production trust_domain {trust_domain!r} rejected under production enforcement"
        )
    if enforce_production_trust and rec.get("synthetic_test_only") is True:
        errs.append("synthetic_test_only=True receipt rejected under production enforcement")

    return errs


def verify_disposition_precision(
    prompt_a: str,
    prompt_b: str,
    declared_sha_a: str,
    declared_sha_b: str,
    declared_similarity: float,
    *,
    precision_decimals: int = 6,
    threshold: float = 0.80,
) -> list[str]:
    """Verify hash bindings AND recomputed trigram Jaccard similarity at exact declared precision."""
    errs: list[str] = []
    if sha256_text(prompt_a) != declared_sha_a:
        errs.append("disposition prompt_a_sha256 mismatch")
    if sha256_text(prompt_b) != declared_sha_b:
        errs.append("disposition prompt_b_sha256 mismatch")
    recomputed = trigram_jaccard(char_trigrams(prompt_a), char_trigrams(prompt_b))
    if recomputed < threshold:
        errs.append(f"recomputed Jaccard {recomputed:.6f} < {threshold:.2f} (stale/orphaned disposition)")
    r_rounded = round(recomputed, precision_decimals)
    d_rounded = round(float(declared_similarity), precision_decimals)
    if abs(r_rounded - d_rounded) > 10 ** (-precision_decimals):
        errs.append(
            f"disposition similarity mismatch at {precision_decimals}dp: declared={d_rounded:.6f} != recomputed={r_rounded:.6f}"
        )
    return errs


def verify_historical_screening_completeness(
    screened_files: dict[str, str],
    *,
    required_files_map: dict[str, str],
    waiver_obj: dict[str, Any] | None,
) -> tuple[bool, list[str]]:
    """Enforce complete screening over ALL 4 canonical files OR valid external human waiver."""
    errs: list[str] = []
    if waiver_obj and waiver_obj.get("waived") is True:
        w_ref = str(waiver_obj.get("waiver_approval_ref", ""))
        w_id = str(waiver_obj.get("waiver_approver_id", ""))
        w_reason = str(waiver_obj.get("waiver_reason", ""))
        if not ACTOR_ID_RE.match(w_id):
            errs.append("screening waiver: invalid waiver_approver_id")
        if len(w_ref.strip()) < 5 or w_ref.strip().upper().startswith("PENDING"):
            errs.append("screening waiver: invalid/pending waiver_approval_ref")
        if len(w_reason.strip()) < 10:
            errs.append("screening waiver: rationale must be >= 10 chars")
        return len(errs) == 0, errs

    missing = sorted(set(required_files_map.keys()) - set(screened_files.keys()))
    if missing:
        errs.append(f"Incomplete historical screening for seal: missing files {missing}")
    for fname, exp_hash in required_files_map.items():
        if fname in screened_files and screened_files[fname] != exp_hash:
            errs.append(f"Historical file hash mismatch for {fname}: {screened_files[fname]} != {exp_hash}")
    return len(errs) == 0, errs


def evaluate_trust_boundary_closure(
    *,
    candidate_dir: str,
    candidate_manifest_path: str,
    prompts_sha256: str,
    labels_sha256: str,
    dispositions_sha256: str,
    protocol_sha256: str,
    catalog_sha256: str,
    structure_valid: bool,
    integrity_verified: bool,
    dispositions_precision_ok: bool,
    screened_files: dict[str, str],
    required_historical_map: dict[str, str],
    seal_trust_anchor_path: str | None = None,
    seal_trusted_sha256: str | None = None,
    eval_trust_anchor_path: str | None = None,
    eval_trusted_sha256: str | None = None,
    expected_eval_config_id: str = "TRACK_B_DEV_V1_5CELL_REV2",
    expected_eval_config_sha256: str | None = None,
    consumed_nonces: set[str] | None = None,
    hmac_key: bytes | None = None,
    enforce_production_trust: bool = True,
    used_synthetic_allowlist: bool = False,
) -> dict[str, Any]:
    """Evaluate strictly separated seal_verified and evaluation_authorized states."""
    errors: list[str] = []
    cand_real = check_no_symlinks_and_safe_path(candidate_dir, "candidate_dir")
    man_real = check_no_symlinks_and_safe_path(candidate_manifest_path, "candidate_manifest")
    manifest_sha = sha256_file(man_real)

    if used_synthetic_allowlist:
        errors.append("Seal and evaluation forbid SyntheticHistoricalAllowlist")
    if not structure_valid:
        errors.append("Dataset structural validation failed")
    if not integrity_verified:
        errors.append("Dataset file integrity check failed")
    if not dispositions_precision_ok:
        errors.append("Disposition similarity precision verification failed")

    # 1. Verify External Seal Trust Anchor (FDEV-R2-01 & FDEV-R2-02)
    seal_ok = False
    seal_waiver: dict[str, Any] | None = None
    if not seal_trust_anchor_path:
        errors.append("Seal requires external --seal-trust-anchor outside candidate tree")
    else:
        seal_real = check_no_symlinks_and_safe_path(seal_trust_anchor_path, "seal_trust_anchor", block_restricted=True)
        seal_rec = strict_json_load_file(seal_real)
        seal_errs = _verify_trust_anchor_integrity(
            seal_rec,
            anchor_real_path=seal_real,
            candidate_dir_real=cand_real,
            trusted_receipt_sha256=seal_trusted_sha256,
            hmac_key=hmac_key,
            enforce_production_trust=enforce_production_trust,
        )
        if seal_rec.get("receipt_type") != "TRACK_B_DEV_V1_SEAL_AUTHORIZATION_REV2":
            seal_errs.append("seal trust anchor: invalid receipt_type")
        if seal_rec.get("approved") is not True:
            seal_errs.append("seal trust anchor: approved != True")
        nonce = seal_rec.get("nonce")
        if not isinstance(nonce, str) or len(nonce) < 8:
            seal_errs.append("seal trust anchor: missing anti-replay nonce")
        elif consumed_nonces is not None and nonce in consumed_nonces:
            seal_errs.append(f"seal trust anchor: replayed nonce {nonce!r}")

        bindings = seal_rec.get("bound_artifacts", {})
        expected_bindings = {
            "prompts_sha256": prompts_sha256,
            "labels_sha256": labels_sha256,
            "dispositions_sha256": dispositions_sha256,
            "protocol_sha256": protocol_sha256,
            "catalog_sha256": catalog_sha256,
        }
        for k, exp_v in expected_bindings.items():
            if bindings.get(k) != exp_v:
                seal_errs.append(f"seal binding mismatch on {k}: {bindings.get(k)!r} != {exp_v!r}")

        seal_waiver = seal_rec.get("historical_screening_waiver")
        scr_ok, scr_errs = verify_historical_screening_completeness(
            screened_files,
            required_files_map=required_historical_map,
            waiver_obj=seal_waiver if isinstance(seal_waiver, dict) else None,
        )
        if not scr_ok:
            seal_errs.extend(scr_errs)
        # If screening wasn't waived, verify seal trust anchor commits to exact screening evidence
        if not (isinstance(seal_waiver, dict) and seal_waiver.get("waived") is True):
            if seal_rec.get("screened_historical_hashes") != screened_files:
                seal_errs.append("seal trust anchor: screened_historical_hashes binding mismatch")

        errors.extend(seal_errs)
        if not errors:
            seal_ok = True

    # 2. Verify SEPARATE External Evaluation Authorization (never inferred from seal_ok!)
    eval_ok = False
    eval_errors: list[str] = []
    if seal_ok and eval_trust_anchor_path:
        eval_real = check_no_symlinks_and_safe_path(eval_trust_anchor_path, "eval_trust_anchor", block_restricted=True)
        eval_rec = strict_json_load_file(eval_real)
        eval_errors.extend(
            _verify_trust_anchor_integrity(
                eval_rec,
                anchor_real_path=eval_real,
                candidate_dir_real=cand_real,
                trusted_receipt_sha256=eval_trusted_sha256,
                hmac_key=hmac_key,
                enforce_production_trust=enforce_production_trust,
            )
        )
        if eval_rec.get("receipt_type") != "TRACK_B_DEV_V1_EVALUATION_AUTHORIZATION_REV2":
            eval_errors.append("eval trust anchor: invalid receipt_type")
        if eval_rec.get("approved") is not True:
            eval_errors.append("eval trust anchor: approved != True")
        ev_nonce = eval_rec.get("nonce")
        if not isinstance(ev_nonce, str) or len(ev_nonce) < 8:
            eval_errors.append("eval trust anchor: missing anti-replay nonce")
        elif consumed_nonces is not None and ev_nonce in consumed_nonces:
            eval_errors.append(f"eval trust anchor: replayed nonce {ev_nonce!r}")
        if eval_rec.get("sealed_manifest_sha256") != manifest_sha:
            eval_errors.append("eval trust anchor: sealed_manifest_sha256 mismatch")
        if eval_rec.get("prompts_sha256") != prompts_sha256 or eval_rec.get("labels_sha256") != labels_sha256:
            eval_errors.append("eval trust anchor: prompts/labels hash mismatch")
        if eval_rec.get("approved_experimental_config_id") != expected_eval_config_id:
            eval_errors.append("eval trust anchor: experimental config_id mismatch")
        if expected_eval_config_sha256 and eval_rec.get("approved_experimental_config_sha256") != expected_eval_config_sha256:
            eval_errors.append("eval trust anchor: approved_experimental_config_sha256 mismatch")
        if not eval_errors:
            eval_ok = True

    return {
        "structure_valid": bool(structure_valid and dispositions_precision_ok),
        "integrity_verified": bool(integrity_verified),
        "seal_verified": bool(seal_ok),
        "evaluation_authorized": bool(eval_ok),
        "errors": errors,
        "evaluation_errors": eval_errors,
    }
