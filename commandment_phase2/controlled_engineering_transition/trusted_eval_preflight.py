"""Fail-Closed Trusted Evaluation Preflight Engine (Workstream A).

Remediates independent audit findings CLOSURE-A01 through CLOSURE-A04:
- CLOSURE-A01: Never trusts caller-supplied hashes or structural/integrity flags. Reads each
  candidate file ONCE as raw bytes, hashes those exact bytes, parses strictly from those
  bytes, validates dataset structure/uniqueness/roles/dispositions directly, and binds
  authorization and execution to that immutable validated snapshot.
- CLOSURE-A02: Requires non-optional 64-hex `pinned_eval_config_sha256` from the trusted
  governance bundle and verifies the actual evaluation configuration file bytes on disk.
- CLOSURE-A03: Separates reusable sealing attestations from single-use execution permissions
  backed by a persistent ledger updated atomically (`temp + flush + os.fsync + os.replace`).
- CLOSURE-A04: Derives non-empty `required_historical_files` strictly from external trusted
  governance configuration (never empty caller dicts), preserves quarantine/symlink blocks,
  ignores legacy validator `evaluation_authorized` shortcuts, and guarantees synthetic test
  contexts NEVER set `real_evaluation_authorized = True`.

Proposed Governance Notice:
  Requiring complete 4-file historical screening or an authenticated human waiver remains a
  proposed methodological decision requiring human approval (`FDEV-R2-02` / `D-DEV-PREFLIGHT-01`).
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import tempfile
from typing import Any


RESTRICTED_PATH_TOKENS: tuple[str, ...] = (
    "confirmation",
    "writex",
    "dev_extension",
    "blind",
    "quarantine",
)
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
ACTOR_ID_RE = re.compile(r"^[A-Za-z0-9_.\-]{3,64}$")


def strict_json_loads(raw_text: str) -> Any:
    """Parse JSON while rejecting duplicate keys deterministically."""

    def _reject_dups(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        obj: dict[str, Any] = {}
        for k, v in pairs:
            if k in obj:
                raise ValueError(f"Duplicate JSON key rejected: {k!r}")
            obj[k] = v
        return obj

    return json.loads(raw_text, object_pairs_hook=_reject_dups)


def _check_safe_path(path_str: str, label: str, *, block_restricted: bool = True) -> str:
    if not isinstance(path_str, str) or not path_str.strip():
        raise PermissionError(f"{label}: empty path")
    p_obj = Path(path_str)
    if ".." in p_obj.parts:
        raise PermissionError(f"{label}: traversal '..' forbidden ({path_str})")
    if block_restricted:
        low = path_str.lower()
        for tok in RESTRICTED_PATH_TOKENS:
            if tok in low:
                raise PermissionError(f"{label}: quarantined/restricted token {tok!r} forbidden ({path_str})")
    abs_p = Path(os.path.abspath(path_str))
    for anc in (abs_p, *abs_p.parents):
        if anc.exists() and anc.is_symlink():
            raise PermissionError(f"{label}: symlink forbidden at {anc}")
    return os.path.realpath(path_str)


def _assert_outside_candidate(target_real: str, candidate_dir_real: str, label: str) -> None:
    try:
        if os.path.commonpath([candidate_dir_real, target_real]) == candidate_dir_real:
            raise PermissionError(
                f"Trust boundary violation: {label} ({target_real}) sits inside candidate dir ({candidate_dir_real})"
            )
    except ValueError:
        pass  # Distinct drive letters -> disjoint


def read_once_bytes_sha256(path_str: str, label: str, *, block_restricted: bool = True) -> tuple[str, bytes, str]:
    """Safely open file ONCE as raw bytes, returning (realpath, raw_bytes, lowercase_sha256)."""
    real_p = _check_safe_path(path_str, label, block_restricted=block_restricted)
    if not os.path.isfile(real_p):
        raise FileNotFoundError(f"{label} not found: {real_p}")
    with open(real_p, "rb") as f:
        raw = f.read()
    digest = hashlib.sha256(raw).hexdigest().lower()
    return real_p, raw, digest


def compute_canonical_hmac(payload: dict[str, Any], key_bytes: bytes) -> str:
    body = {k: v for k, v in payload.items() if k != "hmac_sha256"}
    canon = json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hmac.new(key_bytes, canon, hashlib.sha256).hexdigest().lower()


def _normalize_exact(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def _char_trigrams(text: str) -> set[str]:
    n = _normalize_exact(text)
    if len(n) < 3:
        return {n} if n else set()
    return {n[i : i + 3] for i in range(len(n) - 2)}


def _trigram_jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


@dataclass(frozen=True)
class ImmutableDatasetSnapshot:
    prompts_sha256: str
    labels_sha256: str
    dispositions_sha256: str
    manifest_sha256: str
    protocol_sha256: str
    catalog_sha256: str
    prompt_count: int
    label_count: int
    structure_valid: bool
    integrity_verified: bool
    structure_errors: tuple[str, ...]
    integrity_errors: tuple[str, ...]


def _load_and_validate_snapshot_from_bytes(
    *,
    candidate_dir_real: str,
    prompts_path: str,
    labels_path: str,
    dispositions_path: str,
    manifest_path: str,
    trusted_protocol_sha256: str,
    trusted_catalog_sha256: str,
    canonical_skill_ids: frozenset[str],
    require_full_quotas: bool = False,
) -> ImmutableDatasetSnapshot:
    """Single-read byte-to-parse validation directly from disk (no caller-supplied hashes/booleans)."""
    s_errs: list[str] = []
    i_errs: list[str] = []

    p_real, p_bytes, p_sha = read_once_bytes_sha256(prompts_path, "prompts_file")
    l_real, l_bytes, l_sha = read_once_bytes_sha256(labels_path, "labels_file")
    d_real, d_bytes, d_sha = read_once_bytes_sha256(dispositions_path, "dispositions_file")
    m_real, m_bytes, m_sha = read_once_bytes_sha256(manifest_path, "manifest_file")

    for lbl, rp in (("prompts", p_real), ("labels", l_real), ("dispositions", d_real), ("manifest", m_real)):
        if os.path.commonpath([candidate_dir_real, rp]) != candidate_dir_real:
            i_errs.append(f"{lbl} escapes candidate directory: {rp}")

    try:
        man = strict_json_loads(m_bytes.decode("utf-8"))
    except Exception as exc:
        i_errs.append(f"manifest parse error: {exc}")
        man = {}

    if not isinstance(man, dict):
        i_errs.append("manifest must be a JSON object")
        man = {}

    # Parse JSONL prompts & labels from the EXACT bytes already hashed above
    p_rows: list[dict[str, Any]] = []
    l_rows: list[dict[str, Any]] = []
    for idx, line in enumerate(p_bytes.decode("utf-8").splitlines(), 1):
        if line.strip():
            rec = strict_json_loads(line)
            if not isinstance(rec, dict):
                s_errs.append(f"prompt line {idx} must be JSON object")
            else:
                p_rows.append(rec)
    for idx, line in enumerate(l_bytes.decode("utf-8").splitlines(), 1):
        if line.strip():
            rec = strict_json_loads(line)
            if not isinstance(rec, dict):
                s_errs.append(f"label line {idx} must be JSON object")
            else:
                l_rows.append(rec)

    try:
        disp_obj = strict_json_loads(d_bytes.decode("utf-8"))
    except Exception as exc:
        s_errs.append(f"dispositions parse error: {exc}")
        disp_obj = {}

    # Check manifest integrity commitments against real disk bytes
    if man.get("protocol_sha256") != trusted_protocol_sha256:
        i_errs.append("manifest protocol_sha256 != trusted governance protocol_sha256")
    if man.get("canonical_catalog_sha256") != trusted_catalog_sha256:
        i_errs.append("manifest canonical_catalog_sha256 != trusted governance catalog_sha256")

    for fkey, real_p, real_bytes, real_sha, rec_cnt in (
        ("prompts_file", p_real, p_bytes, p_sha, len(p_rows)),
        ("labels_file", l_real, l_bytes, l_sha, len(l_rows)),
        ("dispositions_file", d_real, d_bytes, d_sha, len(disp_obj.get("dispositions", [])) if isinstance(disp_obj, dict) else -1),
    ):
        fm = man.get(fkey)
        if not isinstance(fm, dict):
            i_errs.append(f"manifest missing {fkey} metadata")
            continue
        if fm.get("sha256") != real_sha:
            i_errs.append(f"manifest {fkey}.sha256 mismatch: {fm.get('sha256')!r} != {real_sha!r}")
        if fm.get("bytes") != len(real_bytes):
            i_errs.append(f"manifest {fkey}.bytes mismatch: {fm.get('bytes')!r} != {len(real_bytes)}")
        cnt_field = "disposition_count" if fkey == "dispositions_file" else "record_count"
        if fm.get(cnt_field) != rec_cnt:
            i_errs.append(f"manifest {fkey}.{cnt_field} mismatch")

    # Structural & role separation + near-duplicate / disposition verification
    p_by_id: dict[str, dict[str, Any]] = {}
    l_by_id: dict[str, dict[str, Any]] = {}
    for rec in p_rows:
        pid = rec.get("id")
        if not isinstance(pid, str) or not pid:
            s_errs.append("prompt missing valid id")
        elif pid in p_by_id:
            s_errs.append(f"duplicate prompt id: {pid}")
        else:
            p_by_id[pid] = rec

    for rec in l_rows:
        pid = rec.get("id")
        if not isinstance(pid, str) or not pid:
            s_errs.append("label missing valid id")
        elif pid in l_by_id:
            s_errs.append(f"duplicate label id: {pid}")
        else:
            l_by_id[pid] = rec
            for sid in rec.get("required_skill_ids", []):
                if sid not in canonical_skill_ids:
                    s_errs.append(f"label {pid}: non-canonical skill_id {sid!r}")

    if set(p_by_id.keys()) != set(l_by_id.keys()):
        s_errs.append("1:1 prompt-to-label id mismatch")

    for pid in sorted(set(p_by_id.keys()) & set(l_by_id.keys())):
        pr, lb = p_by_id[pid], l_by_id[pid]
        actors = [
            pr.get("author_id"),
            lb.get("annotator_a_id"),
            lb.get("annotator_b_id"),
            lb.get("adjudicator_id"),
        ]
        non_empty = [a for a in actors if a]
        if len(non_empty) != len(set(non_empty)):
            s_errs.append(f"role separation violated on {pid}")

    if require_full_quotas and len(p_by_id) != 400:
        s_errs.append(f"full dataset requires 400 prompts, found {len(p_by_id)}")

    # Exact duplicate rejection & trigram >= 0.80 recomputation
    seen_exact: dict[str, str] = {}
    tgs: list[tuple[str, str, set[str]]] = []
    for pid, pr in sorted(p_by_id.items()):
        txt = str(pr.get("prompt", ""))
        norm = _normalize_exact(txt)
        if norm in seen_exact:
            s_errs.append(f"exact normalized duplicate between {seen_exact[norm]} and {pid}")
        else:
            seen_exact[norm] = pid
        tgs.append((pid, txt, _char_trigrams(txt)))

    disp_map: dict[tuple[str, str, str], dict[str, Any]] = {}
    if isinstance(disp_obj, dict):
        for item in disp_obj.get("dispositions", []):
            if isinstance(item, dict):
                disp_map[(str(item.get("scope")), str(item.get("pair_id_a")), str(item.get("pair_id_b")))] = item

    for i in range(len(tgs)):
        id_a, txt_a, tg_a = tgs[i]
        for j in range(i + 1, len(tgs)):
            id_b, txt_b, tg_b = tgs[j]
            sim = _trigram_jaccard(tg_a, tg_b)
            if sim >= 0.80:
                pkey = ("INTRA_DATASET", id_a, id_b) if id_a <= id_b else ("INTRA_DATASET", id_b, id_a)
                t_first, t_sec = (txt_a, txt_b) if id_a <= id_b else (txt_b, txt_a)
                disp = disp_map.get(pkey)
                if not disp:
                    s_errs.append(f"unresolved near-duplicate pair {pkey[1]} vs {pkey[2]} (J3={sim:.6f})")
                else:
                    if disp.get("prompt_a_sha256") != hashlib.sha256(t_first.encode("utf-8")).hexdigest():
                        s_errs.append(f"stale disposition prompt_a_sha256 for {pkey[1]} vs {pkey[2]}")
                    if disp.get("prompt_b_sha256") != hashlib.sha256(t_sec.encode("utf-8")).hexdigest():
                        s_errs.append(f"stale disposition prompt_b_sha256 for {pkey[1]} vs {pkey[2]}")
                    decl = float(disp.get("measured_trigram_jaccard", -1.0))
                    if abs(round(decl, 6) - round(sim, 6)) > 1e-6:
                        s_errs.append(f"disposition similarity precision mismatch for {pkey[1]} vs {pkey[2]}")

    return ImmutableDatasetSnapshot(
        prompts_sha256=p_sha,
        labels_sha256=l_sha,
        dispositions_sha256=d_sha,
        manifest_sha256=m_sha,
        protocol_sha256=str(man.get("protocol_sha256", "")),
        catalog_sha256=str(man.get("canonical_catalog_sha256", "")),
        prompt_count=len(p_by_id),
        label_count=len(l_by_id),
        structure_valid=(len(s_errs) == 0),
        integrity_verified=(len(i_errs) == 0),
        structure_errors=tuple(s_errs),
        integrity_errors=tuple(i_errs),
    )


def _atomic_write_json(target_path: str, payload: Any) -> None:
    """Persist JSON atomically via same-directory temp file + flush + fsync + os.replace."""
    real_target = _check_safe_path(target_path, "permission_ledger", block_restricted=True)
    parent = os.path.dirname(real_target)
    os.makedirs(parent, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".ledger_", suffix=".tmp", dir=parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, sort_keys=True)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, real_target)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def _verify_external_trust_record(
    *,
    record_path: str,
    candidate_dir_real: str,
    governance_dir_real: str,
    expected_sha256: str | None,
    hmac_key: bytes | None,
    required_trust_domain: str,
    allow_synthetic_unit_test_domain: bool,
    label: str,
) -> tuple[dict[str, Any], list[str], bool]:
    """Read trust anchor once, assert outside candidate tree, verify SHA-256/HMAC & trust domain."""
    errs: list[str] = []
    real_p, raw_bytes, got_sha = read_once_bytes_sha256(record_path, label, block_restricted=True)
    _assert_outside_candidate(real_p, candidate_dir_real, label)

    try:
        rec = strict_json_loads(raw_bytes.decode("utf-8"))
    except Exception as exc:
        return {}, [f"{label} invalid JSON: {exc}"], False

    if not isinstance(rec, dict):
        return {}, [f"{label} must be JSON object"], False

    if expected_sha256 is not None:
        if not HEX64_RE.match(expected_sha256):
            errs.append(f"{label} governance pin is invalid hex64")
        elif got_sha != expected_sha256:
            errs.append(f"{label} sha256 mismatch: {got_sha} != {expected_sha256}")
    elif hmac_key is None:
        errs.append(f"{label} requires external expected_sha256 pin or hmac_key")

    if hmac_key is not None:
        tag = rec.get("hmac_sha256")
        if not isinstance(tag, str) or not HEX64_RE.match(tag):
            errs.append(f"{label} missing valid hmac_sha256")
        else:
            exp_tag = compute_canonical_hmac(rec, hmac_key)
            if not hmac.compare_digest(tag, exp_tag):
                errs.append(f"{label} HMAC-SHA256 verification failed")

    t_domain = str(rec.get("trust_domain", ""))
    if t_domain == required_trust_domain and rec.get("synthetic_test_only") is not True:
        is_synthetic_flag = False
    elif allow_synthetic_unit_test_domain and t_domain == "SYNTHETIC_UNIT_TEST_ONLY":
        is_synthetic_flag = True
    else:
        errs.append(f"{label} untrusted trust_domain={t_domain!r} (required {required_trust_domain!r})")
        is_synthetic_flag = True

    return rec, errs, is_synthetic_flag


def run_fail_closed_preflight(
    *,
    candidate_dir: str,
    prompts_path: str,
    labels_path: str,
    dispositions_path: str,
    manifest_path: str,
    governance_config_path: str,
    seal_attestation_path: str,
    eval_permission_path: str | None = None,
    eval_config_file_path: str | None = None,
    consumed_ledger_path: str | None = None,
    screened_historical_hashes: dict[str, str] | None = None,
    consume_single_use_permission: bool = False,
    legacy_validator_claimed_eval_authorized: bool | None = None,
    hmac_key: bytes | None = None,
    allow_synthetic_unit_test_domain: bool = False,
    require_full_quotas: bool = False,
) -> dict[str, Any]:
    """Execute fail-closed evaluation preflight over real disk bytes and trusted governance."""
    cand_real = _check_safe_path(candidate_dir, "candidate_dir", block_restricted=True)
    gov_real, gov_bytes, _ = read_once_bytes_sha256(governance_config_path, "governance_config", block_restricted=True)
    _assert_outside_candidate(gov_real, cand_real, "governance_config")
    gov_dir_real = os.path.dirname(gov_real)

    gov = strict_json_loads(gov_bytes.decode("utf-8"))
    if not isinstance(gov, dict):
        raise ValueError("governance_config must be JSON object")

    req_hist_map = gov.get("required_historical_files")
    if not isinstance(req_hist_map, dict) or not req_hist_map:
        raise ValueError("CLOSURE-A04: trusted governance must supply non-empty required_historical_files")
    for fname, fhash in req_hist_map.items():
        if not isinstance(fname, str) or not isinstance(fhash, str) or not HEX64_RE.match(fhash):
            raise ValueError(f"CLOSURE-A04: invalid governance historical file hash entry {fname!r}")

    pinned_proto_sha = str(gov.get("pinned_protocol_sha256", ""))
    pinned_cat_sha = str(gov.get("pinned_catalog_sha256", ""))
    pinned_eval_cfg_id = str(gov.get("pinned_eval_config_id", ""))
    pinned_eval_cfg_sha = str(gov.get("pinned_eval_config_sha256", ""))
    if not all(HEX64_RE.match(x) for x in (pinned_proto_sha, pinned_cat_sha, pinned_eval_cfg_sha)):
        raise ValueError("CLOSURE-A02: trusted governance must provide valid 64-hex protocol, catalog, and eval_config hashes")
    if not pinned_eval_cfg_id:
        raise ValueError("CLOSURE-A02: trusted governance must provide pinned_eval_config_id")

    canonical_skills = frozenset(gov.get("canonical_skill_ids", []))
    if not canonical_skills:
        raise ValueError("Trusted governance must supply non-empty canonical_skill_ids")

    # Note: legacy_validator_claimed_eval_authorized is NEVER trusted to bypass preflight!
    _ = legacy_validator_claimed_eval_authorized

    snapshot = _load_and_validate_snapshot_from_bytes(
        candidate_dir_real=cand_real,
        prompts_path=prompts_path,
        labels_path=labels_path,
        dispositions_path=dispositions_path,
        manifest_path=manifest_path,
        trusted_protocol_sha256=pinned_proto_sha,
        trusted_catalog_sha256=pinned_cat_sha,
        canonical_skill_ids=canonical_skills,
        require_full_quotas=require_full_quotas,
    )

    seal_errors: list[str] = list(snapshot.structure_errors) + list(snapshot.integrity_errors)

    # Verify Reusable Sealing Attestation (never single-use consumed)
    seal_rec, seal_trust_errs, seal_is_synth = _verify_external_trust_record(
        record_path=seal_attestation_path,
        candidate_dir_real=cand_real,
        governance_dir_real=gov_dir_real,
        expected_sha256=gov.get("pinned_seal_attestation_sha256"),
        hmac_key=hmac_key,
        required_trust_domain="PRODUCTION_HUMAN_TRUST_ANCHOR",
        allow_synthetic_unit_test_domain=allow_synthetic_unit_test_domain,
        label="seal_attestation",
    )
    seal_errors.extend(seal_trust_errs)

    if seal_rec:
        if seal_rec.get("receipt_type") != "TRACK_B_DEV_V1_REUSABLE_SEAL_ATTESTATION":
            seal_errors.append("seal_attestation: invalid receipt_type")
        if seal_rec.get("approved") is not True:
            seal_errors.append("seal_attestation: approved != True")
        if not ACTOR_ID_RE.match(str(seal_rec.get("approver_id", ""))):
            seal_errors.append("seal_attestation: invalid approver_id")
        bindings = seal_rec.get("bound_snapshot", {})
        for k, actual_v in (
            ("prompts_sha256", snapshot.prompts_sha256),
            ("labels_sha256", snapshot.labels_sha256),
            ("dispositions_sha256", snapshot.dispositions_sha256),
            ("manifest_sha256", snapshot.manifest_sha256),
            ("protocol_sha256", pinned_proto_sha),
            ("catalog_sha256", pinned_cat_sha),
        ):
            if bindings.get(k) != actual_v:
                seal_errors.append(f"seal_attestation snapshot binding mismatch on {k}")

        # Complete 4-file screening OR external human waiver inside seal attestation
        waiver = seal_rec.get("historical_screening_waiver")
        if isinstance(waiver, dict) and waiver.get("waived") is True:
            if not ACTOR_ID_RE.match(str(waiver.get("waiver_approver_id", ""))):
                seal_errors.append("seal_attestation waiver invalid waiver_approver_id")
            if len(str(waiver.get("waiver_reason", "")).strip()) < 10:
                seal_errors.append("seal_attestation waiver requires detailed rationale")
        else:
            scr = screened_historical_hashes or {}
            missing = sorted(set(req_hist_map.keys()) - set(scr.keys()))
            if missing:
                seal_errors.append(f"CLOSURE-A04: incomplete historical screening, missing {missing}")
            for fname, exp_h in req_hist_map.items():
                if fname in scr and scr[fname] != exp_h:
                    seal_errors.append(f"historical screening hash mismatch for {fname}")
            if seal_rec.get("screened_historical_hashes") != scr:
                seal_errors.append("seal_attestation screened_historical_hashes mismatch")

    seal_verified = (len(seal_errors) == 0)

    # Verify Single-Use Experiment Execution Permission separately from reusable seal
    eval_errors: list[str] = []
    eval_is_synth = True
    eval_verified = False
    permission_consumed = False
    consumed_permission_id: str | None = None

    if seal_verified and eval_permission_path is not None:
        ev_rec, ev_trust_errs, eval_is_synth = _verify_external_trust_record(
            record_path=eval_permission_path,
            candidate_dir_real=cand_real,
            governance_dir_real=gov_dir_real,
            expected_sha256=gov.get("pinned_eval_permission_sha256"),
            hmac_key=hmac_key,
            required_trust_domain="PRODUCTION_HUMAN_TRUST_ANCHOR",
            allow_synthetic_unit_test_domain=allow_synthetic_unit_test_domain,
            label="eval_permission",
        )
        eval_errors.extend(ev_trust_errs)

        if ev_rec:
            if ev_rec.get("receipt_type") != "TRACK_B_DEV_V1_SINGLE_USE_EXECUTION_PERMISSION":
                eval_errors.append("eval_permission: invalid receipt_type")
            if ev_rec.get("approved") is not True:
                eval_errors.append("eval_permission: approved != True")
            perm_id = ev_rec.get("permission_id")
            if not isinstance(perm_id, str) or len(perm_id.strip()) < 8:
                eval_errors.append("eval_permission: missing valid single-use permission_id")
            else:
                consumed_permission_id = perm_id

            if ev_rec.get("sealed_manifest_sha256") != snapshot.manifest_sha256:
                eval_errors.append("eval_permission: sealed_manifest_sha256 mismatch")
            if ev_rec.get("prompts_sha256") != snapshot.prompts_sha256 or ev_rec.get("labels_sha256") != snapshot.labels_sha256:
                eval_errors.append("eval_permission: prompts/labels hash mismatch")
            if ev_rec.get("approved_eval_config_id") != pinned_eval_cfg_id:
                eval_errors.append("eval_permission: approved_eval_config_id mismatch")
            if ev_rec.get("approved_eval_config_sha256") != pinned_eval_cfg_sha:
                eval_errors.append("CLOSURE-A02: approved_eval_config_sha256 mismatch")

            if eval_config_file_path is None:
                eval_errors.append("CLOSURE-A02: eval_config_file_path required to verify disk config bytes")
            else:
                _, _, got_cfg_sha = read_once_bytes_sha256(eval_config_file_path, "eval_config_file")
                if got_cfg_sha != pinned_eval_cfg_sha:
                    eval_errors.append(f"CLOSURE-A02: disk eval config hash {got_cfg_sha} != {pinned_eval_cfg_sha}")

            # Persistent ledger check (CLOSURE-A03)
            ledger_data: dict[str, Any] = {"consumed_permissions": []}
            ledger_real: str | None = None
            if not consumed_ledger_path:
                eval_errors.append("CLOSURE-A03: consumed_ledger_path is required for single-use execution permission")
            else:
                ledger_real = _check_safe_path(consumed_ledger_path, "consumed_ledger", block_restricted=True)
                _assert_outside_candidate(ledger_real, cand_real, "consumed_ledger")
                if os.path.exists(ledger_real):
                    _, l_raw, _ = read_once_bytes_sha256(ledger_real, "consumed_ledger")
                    loaded = strict_json_loads(l_raw.decode("utf-8"))
                    if not isinstance(loaded, dict) or not isinstance(loaded.get("consumed_permissions"), list):
                        eval_errors.append("consumed_ledger malformed")
                    else:
                        ledger_data = loaded
                if consumed_permission_id and consumed_permission_id in set(ledger_data.get("consumed_permissions", [])):
                    eval_errors.append(f"CLOSURE-A03: permission_id {consumed_permission_id!r} already consumed (replay blocked)")

            if not eval_errors:
                eval_verified = True
                if consume_single_use_permission and ledger_real and consumed_permission_id:
                    updated = {
                        "consumed_permissions": sorted(
                            set(ledger_data.get("consumed_permissions", [])) | {consumed_permission_id}
                        )
                    }
                    _atomic_write_json(ledger_real, updated)
                    permission_consumed = True

    # Crucial security contract: synthetic trust NEVER confers real evaluation authorization!
    used_any_synthetic = seal_is_synth or eval_is_synth
    real_eval_authorized = bool(eval_verified and not used_any_synthetic)
    synthetic_sandbox_passed = bool(eval_verified and used_any_synthetic)

    return {
        "structure_valid": snapshot.structure_valid,
        "integrity_verified": snapshot.integrity_verified,
        "seal_verified": seal_verified,
        "evaluation_authorized": real_eval_authorized,
        "synthetic_preflight_verified": synthetic_sandbox_passed,
        "permission_consumed": permission_consumed,
        "consumed_permission_id": consumed_permission_id if permission_consumed else None,
        "validated_snapshot_hashes": {
            "prompts_sha256": snapshot.prompts_sha256,
            "labels_sha256": snapshot.labels_sha256,
            "dispositions_sha256": snapshot.dispositions_sha256,
            "manifest_sha256": snapshot.manifest_sha256,
        },
        "screening_policy_status": "PROPOSED_COMPLETE_SCREENING_OR_WAIVER_UNAPPROVED",
        "seal_errors": seal_errors,
        "evaluation_errors": eval_errors,
    }
