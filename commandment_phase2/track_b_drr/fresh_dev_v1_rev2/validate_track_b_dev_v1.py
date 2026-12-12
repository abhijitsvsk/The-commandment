#!/usr/bin/env python3
"""
validate_track_b_dev_v1.py (Revision 2 — Corrective Engineering FDEV-01..FDEV-06)
Standard-library-only dataset validator for TRACK_B_DEV_V1.

Closes all six independent-review findings (FDEV-01 through FDEV-06) and schema/CLI audits:
- Strict duplicate-key rejection on all JSON / JSONL parsing (CONS-01).
- Explicit mode separation: empty-template | draft | full | seal (FDEV-01, CONS-03).
- Seal verification locks manifest schema, protocol SHA-256, catalog SHA-256,
  file byte sizes/hashes/record counts, hash-bound duplicate dispositions, and
  verified human seal authorization receipts (status strings alone never certify).
- Hash-bound near-duplicate disposition enforcement for J3 >= 0.80 collisions
  with automatic rejection of unresolved or stale dispositions during seal (FDEV-02).
- Pairwise distinct actor checks (author, annotator_a, annotator_b, adjudicator),
  full nested annotator validation, consensus truthfulness on AGREE_UNANIMOUS,
  and mandatory adjudicator_id + adjudication_rationale on ADJUDICATED (FDEV-03, CONS-02).
- Fail-closed historical overlap allowlist requiring explicit authorization receipt,
  symlink/traversal rejection, realpath resolution, and pinned SHA-256 checks;
  synthetic test allowlists are strictly forbidden in seal mode (FDEV-04, FDEV-06).
- Self-contained bundled reference resolution inside standalone export packages (FDEV-06).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
DRR_DIR = os.path.abspath(os.path.join(THIS_DIR, ".."))
PHASE2_DIR = os.path.abspath(os.path.join(DRR_DIR, ".."))
ARCH_DIR = os.path.join(PHASE2_DIR, "architecture_investigation")

BUNDLED_CATALOG_PATH = os.path.join(THIS_DIR, "references", "skill_metadata_router_v4.json")
WORKSPACE_CATALOG_PATH = os.path.join(ARCH_DIR, "indexes", "skill_metadata_router_v4.json")
PINNED_CATALOG_SHA256 = "6204ea03008ba2eafeb6cac2d321c4dfe07a75e7e3e459e4df74b8c9fcc3fa4e"

PROTOCOL_REVISION = "TRACK_B_DEV_V1_PROPOSED_PROTOCOL_REV2"
PINNED_PROTOCOL_REV2_SHA256 = "8f96d6fe584349a762e8ef91afd8e2e5774275c98d5efe50c6e02d641f6b2eb6"

ALLOWED_HISTORICAL_PROMPT_FILES = {
    "phase2_tuning_prompts_frozen_v1.jsonl": "1a8f8239c18d8e7a2c4fda7871e3260ba685865e5eb6ba78f037121441b62a70",
    "development_diagnostic_prompts_v1.jsonl": "4e48b02b4aa985c4d76c57eb4531bf6749d1750b335087b6f97df9a22169f530",
    "development_diagnostic_prompts_v2.jsonl": "155b57baef408a20344b5d5d6eed547bddf338f11c62dffd5a79c3ce0f472b12",
    "development_validation_prompts_v1.jsonl": "91cbe0d4d32a56aba3bc137a335f02d55dd6c7352d80c4820875cde8754b6481",
}

RESTRICTED_PATH_TOKENS = (
    "dev_extension",
    "dev-extension",
    "confirmation",
    "writex",
    "quarantine",
    "blind_qual",
    "blind-qual",
    "fresh_dev_v1",
)

VALID_MODES = ("empty-template", "draft", "full", "seal")

ID_RE = re.compile(r"^TBDEV1-(NEG-ORD|NEG-HARD|SGL|MLT|GAP|XPR)-[0-9]{3}$")
SCENARIO_GROUP_RE = re.compile(r"^[a-z0-9][a-z0-9_]{2,63}$")
ACTOR_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{2,63}$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")

VALID_PARTITIONS = {
    "NEGATIVE_CONTROL",
    "REQUIRED_SINGLE",
    "REQUIRED_MULTI",
    "CAPABILITY_GAP",
    "CROSS_PROVIDER_EDGE",
}
VALID_NEG_SUBTYPES = {"ORDINARY", "HARD_TECHNICAL", "NONE"}
VALID_ADJUDICATOR_STATUS = {"AGREE_UNANIMOUS", "ADJUDICATED"}
VALID_DISPOSITION_DECISIONS = {"KEEP_DISTINCT", "FALSE_POSITIVE_OVERLAP"}
VALID_DISPOSITION_SCOPES = {"INTRA_DATASET", "HISTORICAL_OVERLAP"}

PROMPT_REQUIRED_KEYS = {
    "id",
    "dataset",
    "primary_partition",
    "negative_subtype",
    "task_count",
    "scenario_group",
    "author_id",
    "source_provenance",
    "author_rationale",
    "prompt",
}

ANNOTATOR_REQUIRED_KEYS = {
    "annotator_id",
    "primary_partition",
    "negative_subtype",
    "task_count",
    "required_skill_ids",
    "acceptable_alternatives",
    "ambiguity_flag",
    "rationale",
}

LABEL_REQUIRED_KEYS = {
    "id",
    "dataset",
    "primary_partition",
    "negative_subtype",
    "task_count",
    "required_skill_ids",
    "acceptable_alternatives",
    "annotator_a",
    "annotator_b",
    "adjudicator_status",
    "ambiguity_flag",
    "rationale",
}
LABEL_OPTIONAL_KEYS = {"adjudicator_id", "adjudication_rationale"}

DISPOSITION_TOP_KEYS = {
    "schema_version",
    "dataset_name",
    "trigram_jaccard_threshold",
    "dispositions",
}
DISPOSITION_ITEM_KEYS = {
    "scope",
    "pair_id_a",
    "pair_id_b",
    "prompt_a_sha256",
    "prompt_b_sha256",
    "measured_trigram_jaccard",
    "reviewer_id",
    "decision",
    "rationale",
}

MANIFEST_REQUIRED_KEYS = {
    "schema_version",
    "dataset_name",
    "status",
    "canonical_catalog_sha256",
    "protocol_revision",
    "protocol_sha256",
    "prompts_file",
    "labels_file",
    "dispositions_file",
    "expected_counts",
    "duplicate_policy",
    "historical_overlap_screening",
    "authorization_records",
    "quarantine_attestation",
}

EXPECTED_QUOTAS = {
    "total": 400,
    "negative_ordinary": 60,
    "negative_hard_technical": 60,
    "required_single": 100,
    "required_multi": 100,
    "required_multi_three_plus_tasks_min": 40,
    "capability_gap": 50,
    "cross_provider_edge": 30,
}

GOVERNANCE_NOTICE = (
    "String actor ID distinctness checks do not independently prove human operational separation or blindness."
)


@dataclass(frozen=True)
class SyntheticHistoricalAllowlist:
    """Isolated allowlist strictly for unit tests in temporary sandboxes; rejected by seal mode."""

    sandbox_root: str
    files: dict[str, str]  # basename -> expected sha256


def _reject_duplicate_keys_hook(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"Duplicate JSON key detected: {k!r}")
        obj[k] = v
    return obj


def strict_json_loads(raw_text: str, source_desc: str) -> Any:
    try:
        return json.loads(raw_text, object_pairs_hook=_reject_duplicate_keys_hook)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{source_desc}: invalid JSON: {exc}") from exc
    except ValueError as exc:
        raise ValueError(f"{source_desc}: {exc}") from exc


def strict_json_load_file(path: str) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return strict_json_loads(f.read(), path)


def text_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _is_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def _has_symlink_component(path: str) -> bool:
    p = Path(os.path.abspath(path))
    cur = Path(p.anchor) if p.anchor else Path(".")
    for part in p.parts:
        if part == p.anchor:
            continue
        cur = cur / part
        if cur.is_symlink():
            return True
    return os.path.islink(path)


def _check_no_symlinks(path: str, label: str) -> None:
    if _has_symlink_component(path):
        raise PermissionError(f"{label} rejects symlink or symlinked directory: {path}")


def resolve_default_catalog_path() -> str:
    if os.path.isfile(BUNDLED_CATALOG_PATH):
        return BUNDLED_CATALOG_PATH
    return WORKSPACE_CATALOG_PATH


def load_canonical_skills(catalog_path: str | None = None, verify_hash: bool = True) -> frozenset[str]:
    target = catalog_path or resolve_default_catalog_path()
    _check_no_symlinks(target, "Canonical catalog")
    if verify_hash:
        got = file_sha256(target)
        if got != PINNED_CATALOG_SHA256:
            raise ValueError(f"Canonical catalog hash mismatch: {got} != {PINNED_CATALOG_SHA256}")
    data = strict_json_load_file(target)
    if not isinstance(data, dict) or not isinstance(data.get("skills"), dict):
        raise ValueError("Canonical catalog malformed: missing object 'skills'")
    skills = data["skills"]
    if len(skills) != 95:
        raise ValueError(f"Expected 95 canonical skills, found {len(skills)}")
    return frozenset(skills.keys())


def normalize_text_exact(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def char_trigrams(text: str) -> set[str]:
    norm = " ".join(text.lower().split())
    if len(norm) < 3:
        return {norm} if norm else set()
    return {norm[i : i + 3] for i in range(len(norm) - 2)}


def trigram_jaccard(t1: set[str], t2: set[str]) -> float:
    if not t1 and not t2:
        return 1.0
    if not t1 or not t2:
        return 0.0
    return len(t1 & t2) / len(t1 | t2)


def _read_jsonl(path: str) -> list[dict]:
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, 1):
            s = line.strip()
            if not s:
                continue
            obj = strict_json_loads(s, f"{path}:{idx}")
            if not isinstance(obj, dict):
                raise ValueError(f"{path}:{idx}: record must be JSON object")
            rows.append(obj)
    return rows


def _validate_partition_semantics(
    errs: list[str],
    ctx: str,
    cat: Any,
    sub: Any,
    tcnt: Any,
    req: list[str],
) -> None:
    if cat not in VALID_PARTITIONS:
        errs.append(f"{ctx}: invalid primary_partition {cat!r}")
        return
    if sub not in VALID_NEG_SUBTYPES:
        errs.append(f"{ctx}: invalid negative_subtype {sub!r}")
    if not _is_int(tcnt) or tcnt < 0:
        errs.append(f"{ctx}: invalid task_count {tcnt!r}")
        return

    if cat == "NEGATIVE_CONTROL":
        if sub not in {"ORDINARY", "HARD_TECHNICAL"}:
            errs.append(f"{ctx}: NEGATIVE_CONTROL requires ORDINARY or HARD_TECHNICAL subtype")
        if req:
            errs.append(f"{ctx}: NEGATIVE_CONTROL must have empty required_skill_ids")
        if tcnt != 0:
            errs.append(f"{ctx}: NEGATIVE_CONTROL requires task_count == 0 (got {tcnt})")
    elif cat == "REQUIRED_SINGLE":
        if sub != "NONE":
            errs.append(f"{ctx}: REQUIRED_SINGLE requires negative_subtype == 'NONE'")
        if len(req) != 1:
            errs.append(f"{ctx}: REQUIRED_SINGLE requires exactly 1 required_skill_id (got {len(req)})")
        if tcnt != 1:
            errs.append(f"{ctx}: REQUIRED_SINGLE requires task_count == 1 (got {tcnt})")
    elif cat == "REQUIRED_MULTI":
        if sub != "NONE":
            errs.append(f"{ctx}: REQUIRED_MULTI requires negative_subtype == 'NONE'")
        if len(req) < 2:
            errs.append(f"{ctx}: REQUIRED_MULTI requires >= 2 required_skill_ids (got {len(req)})")
        if tcnt < 2:
            errs.append(f"{ctx}: REQUIRED_MULTI requires task_count >= 2 (got {tcnt})")
    elif cat == "CAPABILITY_GAP":
        if sub != "NONE":
            errs.append(f"{ctx}: CAPABILITY_GAP requires negative_subtype == 'NONE'")
        if req:
            errs.append(f"{ctx}: CAPABILITY_GAP must have empty required_skill_ids")
    elif cat == "CROSS_PROVIDER_EDGE":
        if sub != "NONE":
            errs.append(f"{ctx}: CROSS_PROVIDER_EDGE requires negative_subtype == 'NONE'")
        if len(req) < 1:
            errs.append(f"{ctx}: CROSS_PROVIDER_EDGE requires >= 1 supported canonical skill")
        if tcnt < 1:
            errs.append(f"{ctx}: CROSS_PROVIDER_EDGE requires task_count >= 1 (got {tcnt})")


def _validate_skill_list(
    errs: list[str],
    ctx: str,
    field_name: str,
    val: Any,
    canonical_skills: frozenset[str],
) -> list[str] | None:
    if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
        errs.append(f"{ctx}: {field_name} must be a list of strings")
        return None
    if len(val) != len(set(val)):
        errs.append(f"{ctx}: {field_name} must contain unique canonical skill IDs")
    for s in val:
        if s not in canonical_skills:
            errs.append(f"{ctx}: unknown canonical skill ID in {field_name}: {s!r}")
    return val


def validate_prompt_record(rec: dict, line_no: int) -> list[str]:
    errs: list[str] = []
    keys = set(rec.keys())
    if keys != PROMPT_REQUIRED_KEYS:
        missing = sorted(PROMPT_REQUIRED_KEYS - keys)
        extra = sorted(keys - PROMPT_REQUIRED_KEYS)
        errs.append(f"prompt[L{line_no}]: schema key mismatch missing={missing} extra={extra}")
        return errs

    pid = rec["id"]
    if not isinstance(pid, str) or not ID_RE.match(pid):
        errs.append(f"prompt[L{line_no}]: invalid id {pid!r}")
    if rec["dataset"] != "TRACK_B_DEV_V1":
        errs.append(f"prompt[{pid}]: dataset must be 'TRACK_B_DEV_V1'")
    if rec["primary_partition"] not in VALID_PARTITIONS:
        errs.append(f"prompt[{pid}]: invalid primary_partition {rec['primary_partition']!r}")
    if rec["negative_subtype"] not in VALID_NEG_SUBTYPES:
        errs.append(f"prompt[{pid}]: invalid negative_subtype {rec['negative_subtype']!r}")
    if not _is_int(rec["task_count"]) or rec["task_count"] < 0:
        errs.append(f"prompt[{pid}]: invalid task_count {rec['task_count']!r}")
    if not isinstance(rec["scenario_group"], str) or not SCENARIO_GROUP_RE.match(rec["scenario_group"]):
        errs.append(f"prompt[{pid}]: invalid scenario_group {rec['scenario_group']!r}")
    if not isinstance(rec["author_id"], str) or not ACTOR_ID_RE.match(rec["author_id"]):
        errs.append(f"prompt[{pid}]: invalid author_id {rec['author_id']!r}")
    for field in ("source_provenance", "author_rationale", "prompt"):
        if not isinstance(rec[field], str) or len(rec[field].strip()) < 5:
            errs.append(f"prompt[{pid}]: invalid/short {field}")
    return errs


def _validate_annotator_vote(
    errs: list[str],
    ctx: str,
    vote: Any,
    canonical_skills: frozenset[str],
) -> tuple[str | None, bool]:
    if not isinstance(vote, dict):
        errs.append(f"{ctx}: must be a JSON object")
        return None, False
    keys = set(vote.keys())
    if keys != ANNOTATOR_REQUIRED_KEYS:
        missing = sorted(ANNOTATOR_REQUIRED_KEYS - keys)
        extra = sorted(keys - ANNOTATOR_REQUIRED_KEYS)
        errs.append(f"{ctx}: key mismatch missing={missing} extra={extra}")
        return None, False

    aid = vote["annotator_id"]
    if not isinstance(aid, str) or not ACTOR_ID_RE.match(aid):
        errs.append(f"{ctx}: invalid annotator_id {aid!r}")
        aid = None
    if not isinstance(vote["ambiguity_flag"], bool):
        errs.append(f"{ctx}: ambiguity_flag must be boolean")
    if not isinstance(vote["rationale"], str) or len(vote["rationale"].strip()) < 5:
        errs.append(f"{ctx}: rationale must be a non-empty string >= 5 chars")

    req = _validate_skill_list(errs, ctx, "required_skill_ids", vote["required_skill_ids"], canonical_skills)
    alt = _validate_skill_list(errs, ctx, "acceptable_alternatives", vote["acceptable_alternatives"], canonical_skills)
    if req is not None and alt is not None and (set(req) & set(alt)):
        errs.append(f"{ctx}: required_skill_ids and acceptable_alternatives must be disjoint")

    _validate_partition_semantics(
        errs,
        ctx,
        vote["primary_partition"],
        vote["negative_subtype"],
        vote["task_count"],
        req or [],
    )
    return aid, True


def validate_label_record(
    rec: dict,
    line_no: int,
    canonical_skills: frozenset[str],
    *,
    mode: str = "draft",
) -> list[str]:
    errs: list[str] = []
    keys = set(rec.keys())
    if not LABEL_REQUIRED_KEYS.issubset(keys):
        errs.append(f"label[L{line_no}]: missing keys {sorted(LABEL_REQUIRED_KEYS - keys)}")
        return errs
    extra = keys - (LABEL_REQUIRED_KEYS | LABEL_OPTIONAL_KEYS)
    if extra:
        errs.append(f"label[L{line_no}]: unexpected keys {sorted(extra)}")
        return errs

    pid = rec["id"]
    if not isinstance(pid, str) or not ID_RE.match(pid):
        errs.append(f"label[L{line_no}]: invalid id {pid!r}")
    if rec["dataset"] != "TRACK_B_DEV_V1":
        errs.append(f"label[{pid}]: dataset must be 'TRACK_B_DEV_V1'")

    req = _validate_skill_list(errs, f"label[{pid}]", "required_skill_ids", rec["required_skill_ids"], canonical_skills)
    alt = _validate_skill_list(errs, f"label[{pid}]", "acceptable_alternatives", rec["acceptable_alternatives"], canonical_skills)
    if req is not None and alt is not None and (set(req) & set(alt)):
        errs.append(f"label[{pid}]: required_skill_ids and acceptable_alternatives must be disjoint")

    cat = rec["primary_partition"]
    sub = rec["negative_subtype"]
    tcnt = rec["task_count"]
    _validate_partition_semantics(errs, f"label[{pid}]", cat, sub, tcnt, req or [])

    if not isinstance(rec["ambiguity_flag"], bool):
        errs.append(f"label[{pid}]: ambiguity_flag must be boolean")
    if mode == "seal" and rec["ambiguity_flag"] is True:
        errs.append(f"label[{pid}]: unresolved top-level ambiguity_flag=True cannot be sealed")

    if not isinstance(rec["rationale"], str) or len(rec["rationale"].strip()) < 5:
        errs.append(f"label[{pid}]: rationale must be a non-empty string >= 5 chars")

    ann_a = rec["annotator_a"]
    ann_b = rec["annotator_b"]
    aid_a, ok_a = _validate_annotator_vote(errs, f"label[{pid}].annotator_a", ann_a, canonical_skills)
    aid_b, ok_b = _validate_annotator_vote(errs, f"label[{pid}].annotator_b", ann_b, canonical_skills)

    if aid_a and aid_b and aid_a == aid_b:
        errs.append(f"label[{pid}]: annotator_a and annotator_b must be distinct annotators")

    adj_id = rec.get("adjudicator_id")
    if adj_id is not None:
        if not isinstance(adj_id, str) or not ACTOR_ID_RE.match(adj_id):
            errs.append(f"label[{pid}]: invalid adjudicator_id {adj_id!r}")
        else:
            if aid_a and adj_id == aid_a:
                errs.append(f"label[{pid}]: adjudicator_id cannot equal annotator_a.annotator_id")
            if aid_b and adj_id == aid_b:
                errs.append(f"label[{pid}]: adjudicator_id cannot equal annotator_b.annotator_id")

    adj_status = rec["adjudicator_status"]
    if adj_status not in VALID_ADJUDICATOR_STATUS:
        errs.append(f"label[{pid}]: invalid adjudicator_status {adj_status!r} (must be AGREE_UNANIMOUS or ADJUDICATED)")
        return errs

    if adj_status == "AGREE_UNANIMOUS":
        if ok_a and ok_b and req is not None:
            same_part = ann_a["primary_partition"] == ann_b["primary_partition"] == cat
            same_sub = ann_a["negative_subtype"] == ann_b["negative_subtype"] == sub
            same_tcnt = ann_a["task_count"] == ann_b["task_count"] == tcnt
            same_req = set(ann_a["required_skill_ids"]) == set(ann_b["required_skill_ids"]) == set(req)
            if not (same_part and same_sub and same_tcnt and same_req):
                errs.append(
                    f"label[{pid}]: AGREE_UNANIMOUS requires exact agreement between annotator_a, annotator_b, and final canonical label"
                )
            if ann_a["ambiguity_flag"] or ann_b["ambiguity_flag"] or rec["ambiguity_flag"]:
                errs.append(f"label[{pid}]: AGREE_UNANIMOUS forbidden when ambiguity_flag is True")
    elif adj_status == "ADJUDICATED":
        if not isinstance(adj_id, str) or not ACTOR_ID_RE.match(adj_id):
            errs.append(f"label[{pid}]: ADJUDICATED requires valid adjudicator_id")
        adj_rat = rec.get("adjudication_rationale")
        if not isinstance(adj_rat, str) or len(adj_rat.strip()) < 5:
            errs.append(f"label[{pid}]: ADJUDICATED requires non-empty adjudication_rationale (>= 5 chars)")

    return errs


def verify_historical_overlap_authorization(auth_path: str | None) -> dict[str, Any]:
    if not auth_path:
        raise PermissionError("Historical overlap screening requires --historical-overlap-auth <receipt.json>.")
    _check_no_symlinks(auth_path, "Historical overlap auth receipt")
    if not os.path.isfile(auth_path):
        raise PermissionError(f"Historical overlap auth receipt does not exist: {auth_path}")
    receipt = strict_json_load_file(auth_path)
    if not isinstance(receipt, dict):
        raise PermissionError("Historical overlap auth receipt must be a JSON object.")
    req = {
        "schema_version",
        "receipt_type",
        "dataset_name",
        "approved",
        "approver_id",
        "approval_ref",
        "approved_files",
    }
    if set(receipt.keys()) != req:
        raise PermissionError(f"Historical overlap auth receipt key mismatch: {sorted(receipt.keys())}")
    if receipt["schema_version"] != "track_b_dev_v1_historical_overlap_auth_v1":
        raise PermissionError("Historical overlap auth receipt invalid schema_version.")
    if receipt["receipt_type"] != "TRACK_B_DEV_V1_HISTORICAL_OVERLAP_AUTHORIZATION":
        raise PermissionError("Historical overlap auth receipt invalid receipt_type.")
    if receipt["dataset_name"] != "TRACK_B_DEV_V1":
        raise PermissionError("Historical overlap auth receipt dataset_name must be TRACK_B_DEV_V1.")
    if receipt["approved"] is not True:
        raise PermissionError("Historical overlap auth receipt is not approved (approved != True).")
    if not isinstance(receipt["approver_id"], str) or not ACTOR_ID_RE.match(receipt["approver_id"]):
        raise PermissionError("Historical overlap auth receipt invalid approver_id.")
    ref = receipt["approval_ref"]
    if not isinstance(ref, str) or len(ref.strip()) < 5 or ref.strip().upper().startswith("PENDING"):
        raise PermissionError("Historical overlap auth receipt invalid/pending approval_ref.")
    files = receipt["approved_files"]
    if not isinstance(files, list) or not files or not all(isinstance(x, str) and x in ALLOWED_HISTORICAL_PROMPT_FILES for x in files):
        raise PermissionError("Historical overlap auth receipt approved_files contains invalid or empty allowlist entries.")
    return receipt


def verify_allowlisted_historical_paths(
    paths: list[str],
    *,
    historical_overlap_auth_path: str | None = None,
    synthetic_allowlist: SyntheticHistoricalAllowlist | None = None,
    forbid_synthetic: bool = False,
) -> list[str]:
    if not paths:
        raise PermissionError("Historical overlap path list cannot be empty.")

    if synthetic_allowlist is not None:
        if forbid_synthetic:
            raise PermissionError("Synthetic historical allowlist is strictly forbidden in seal mode.")
        sandbox_real = os.path.realpath(synthetic_allowlist.sandbox_root)
        allowed_map: dict[str, tuple[str, str]] = {}
        for fname, exp_hash in synthetic_allowlist.files.items():
            allowed_map[fname] = (os.path.realpath(os.path.join(sandbox_real, fname)), exp_hash)
    else:
        receipt = verify_historical_overlap_authorization(historical_overlap_auth_path)
        approved_set = set(receipt["approved_files"])
        arch_real = os.path.realpath(ARCH_DIR)
        allowed_map = {
            fname: (os.path.realpath(os.path.join(arch_real, fname)), exp_hash)
            for fname, exp_hash in ALLOWED_HISTORICAL_PROMPT_FILES.items()
            if fname in approved_set
        }

    verified_resolved: list[str] = []
    for raw_p in paths:
        if not isinstance(raw_p, str) or not raw_p.strip():
            raise PermissionError(f"Invalid empty historical path: {raw_p!r}")
        p_obj = Path(raw_p)
        if ".." in p_obj.parts:
            raise PermissionError(f"Path traversal ('..') forbidden in historical overlap path: {raw_p}")
        lowered = raw_p.lower()
        for tok in RESTRICTED_PATH_TOKENS:
            if tok in lowered:
                raise PermissionError(f"Quarantined/restricted token {tok!r} forbidden in historical overlap path: {raw_p}")
        _check_no_symlinks(raw_p, "Historical overlap path")
        resolved = os.path.realpath(raw_p)
        base = os.path.basename(resolved)
        if base not in allowed_map:
            raise PermissionError(f"Unauthorized historical overlap path: {raw_p} (resolved={resolved})")
        expected_real, expected_hash = allowed_map[base]
        if resolved != expected_real:
            raise PermissionError(
                f"Historical path escapes canonical location: resolved={resolved} != expected={expected_real}"
            )
        if not os.path.isfile(resolved):
            raise PermissionError(f"Canonical historical overlap file missing: {resolved}")
        got_hash = file_sha256(resolved)
        if got_hash != expected_hash:
            raise PermissionError(
                f"Historical overlap file hash mismatch for {base}: {got_hash} != {expected_hash}"
            )
        verified_resolved.append(resolved)
    return verified_resolved


def _canonical_pair(
    scope: str, id1: str, txt1: str, id2: str, txt2: str
) -> tuple[str, str, str, str, str]:
    if id1 <= id2:
        return scope, id1, id2, text_sha256(txt1), text_sha256(txt2)
    return scope, id2, id1, text_sha256(txt2), text_sha256(txt1)


def _load_and_validate_dispositions(
    path: str,
) -> tuple[dict[tuple[str, str, str], dict], list[str]]:
    errs: list[str] = []
    _check_no_symlinks(path, "Dispositions file")
    raw = strict_json_load_file(path)
    if not isinstance(raw, dict):
        return {}, [f"dispositions: root must be JSON object in {path}"]
    if set(raw.keys()) != DISPOSITION_TOP_KEYS:
        return {}, [f"dispositions: key mismatch got={sorted(raw.keys())}"]
    if raw["schema_version"] != "track_b_dev_v1_dispositions_rev2":
        errs.append("dispositions: invalid schema_version")
    if raw["dataset_name"] != "TRACK_B_DEV_V1":
        errs.append("dispositions: dataset_name must be 'TRACK_B_DEV_V1'")
    if raw["trigram_jaccard_threshold"] != 0.8:
        errs.append("dispositions: trigram_jaccard_threshold must equal 0.8")
    items = raw["dispositions"]
    if not isinstance(items, list):
        errs.append("dispositions: 'dispositions' must be an array")
        return {}, errs

    by_pair: dict[tuple[str, str, str], dict] = {}
    for idx, item in enumerate(items, 1):
        ctx = f"dispositions[{idx}]"
        if not isinstance(item, dict) or set(item.keys()) != DISPOSITION_ITEM_KEYS:
            errs.append(f"{ctx}: invalid keys")
            continue
        scope = item["scope"]
        if scope not in VALID_DISPOSITION_SCOPES:
            errs.append(f"{ctx}: invalid scope {scope!r}")
        pid_a, pid_b = item["pair_id_a"], item["pair_id_b"]
        if not isinstance(pid_a, str) or not isinstance(pid_b, str) or len(pid_a) < 3 or len(pid_b) < 3:
            errs.append(f"{ctx}: invalid pair_id_a / pair_id_b")
            continue
        if pid_a > pid_b:
            errs.append(f"{ctx}: pair_id_a must be lexically <= pair_id_b ({pid_a!r} > {pid_b!r})")
        for hkey in ("prompt_a_sha256", "prompt_b_sha256"):
            hv = item[hkey]
            if not isinstance(hv, str) or not HEX64_RE.match(hv):
                errs.append(f"{ctx}: invalid {hkey} {hv!r}")
        score = item["measured_trigram_jaccard"]
        if isinstance(score, bool) or not isinstance(score, (int, float)) or not (0.8 <= float(score) <= 1.0):
            errs.append(f"{ctx}: measured_trigram_jaccard must be in [0.8, 1.0]")
        if not isinstance(item["reviewer_id"], str) or not ACTOR_ID_RE.match(item["reviewer_id"]):
            errs.append(f"{ctx}: invalid reviewer_id {item['reviewer_id']!r}")
        if item["decision"] not in VALID_DISPOSITION_DECISIONS:
            errs.append(f"{ctx}: invalid decision {item['decision']!r}")
        if not isinstance(item["rationale"], str) or len(item["rationale"].strip()) < 10:
            errs.append(f"{ctx}: rationale must be >= 10 characters")

        pkey = (scope, pid_a, pid_b)
        if pkey in by_pair:
            errs.append(f"{ctx}: duplicate disposition for pair {pkey}")
        else:
            by_pair[pkey] = item
    return by_pair, errs


def _resolve_manifest_child(manifest_dir: str, rel_path: str, label: str) -> str:
    if not isinstance(rel_path, str) or not rel_path.strip():
        raise ValueError(f"manifest: empty {label} path")
    p_obj = Path(rel_path)
    if p_obj.is_absolute() or ".." in p_obj.parts:
        raise ValueError(f"manifest: {label} path must be a relative subpath without traversal: {rel_path!r}")
    candidate = os.path.join(manifest_dir, rel_path)
    _check_no_symlinks(candidate, f"manifest {label}")
    real_dir = os.path.realpath(manifest_dir)
    real_cand = os.path.realpath(candidate)
    if os.path.commonpath([real_dir, real_cand]) != real_dir:
        raise ValueError(f"manifest: {label} escapes manifest directory: {real_cand}")
    return real_cand


def _validate_manifest_structure(man: Any) -> list[str]:
    errs: list[str] = []
    if not isinstance(man, dict):
        return ["manifest: root must be a JSON object"]
    if set(man.keys()) != MANIFEST_REQUIRED_KEYS:
        missing = sorted(MANIFEST_REQUIRED_KEYS - set(man.keys()))
        extra = sorted(set(man.keys()) - MANIFEST_REQUIRED_KEYS)
        errs.append(f"manifest: key mismatch missing={missing} extra={extra}")
        return errs
    if man["schema_version"] != "track_b_dev_v1_dataset_manifest_rev2":
        errs.append("manifest: schema_version must be 'track_b_dev_v1_dataset_manifest_rev2'")
    if man["dataset_name"] != "TRACK_B_DEV_V1":
        errs.append("manifest: dataset_name must be 'TRACK_B_DEV_V1'")
    if man["canonical_catalog_sha256"] != PINNED_CATALOG_SHA256:
        errs.append("manifest: canonical_catalog_sha256 mismatch")
    if man["protocol_revision"] != PROTOCOL_REVISION:
        errs.append(f"manifest: protocol_revision must be {PROTOCOL_REVISION!r}")
    if man["protocol_sha256"] != PINNED_PROTOCOL_REV2_SHA256:
        errs.append(
            f"manifest: protocol_sha256 mismatch ({man['protocol_sha256']} != {PINNED_PROTOCOL_REV2_SHA256})"
        )

    exp = man["expected_counts"]
    if not isinstance(exp, dict) or set(exp.keys()) != set(EXPECTED_QUOTAS.keys()):
        errs.append("manifest: expected_counts key mismatch")
    else:
        for k, v in EXPECTED_QUOTAS.items():
            if exp[k] != v:
                errs.append(f"manifest: expected_counts[{k}] must equal {v} (got {exp[k]!r})")

    dp = man["duplicate_policy"]
    expected_dp = {
        "exact_normalized_allowed": False,
        "trigram_jaccard_review_threshold": 0.8,
        "disposition_required_for_flagged_pairs": True,
    }
    if dp != expected_dp:
        errs.append("manifest: duplicate_policy mismatch")

    qa = man["quarantine_attestation"]
    expected_qa = {
        "dev_extension_v1_accessed": False,
        "confirmation_suites_accessed": False,
        "historical_dev_only_allowlist": True,
    }
    if qa != expected_qa:
        errs.append("manifest: quarantine_attestation failed")

    for fkey, count_field in (
        ("prompts_file", "record_count"),
        ("labels_file", "record_count"),
        ("dispositions_file", "disposition_count"),
    ):
        fobj = man[fkey]
        if not isinstance(fobj, dict) or set(fobj.keys()) != {"path", "bytes", "sha256", count_field}:
            errs.append(f"manifest: {fkey} key mismatch")
        else:
            if not isinstance(fobj["path"], str) or not fobj["path"].strip():
                errs.append(f"manifest: {fkey}.path must be non-empty string")
            if not _is_int(fobj["bytes"]) or fobj["bytes"] < 0:
                errs.append(f"manifest: {fkey}.bytes must be non-negative int")
            if not _is_int(fobj[count_field]) or fobj[count_field] < 0:
                errs.append(f"manifest: {fkey}.{count_field} must be non-negative int")

    hist = man["historical_overlap_screening"]
    if not isinstance(hist, dict) or set(hist.keys()) != {
        "executed",
        "authorization_receipt_path",
        "authorization_receipt_sha256",
        "allowlist_mode",
    }:
        errs.append("manifest: historical_overlap_screening key mismatch")
    else:
        if not isinstance(hist["executed"], bool):
            errs.append("manifest: historical_overlap_screening.executed must be bool")
        if hist["allowlist_mode"] != "PRODUCTION_CANONICAL_ONLY":
            errs.append("manifest: historical_overlap_screening.allowlist_mode must be PRODUCTION_CANONICAL_ONLY")

    auth = man["authorization_records"]
    if not isinstance(auth, dict) or set(auth.keys()) != {
        "authoring_approval_ref",
        "annotation_approval_ref",
        "seal_approval_ref",
        "seal_authorization_receipt_path",
        "seal_authorization_receipt_sha256",
    }:
        errs.append("manifest: authorization_records key mismatch")
    return errs


def _verify_seal_authorization_receipt(receipt_path: str, expected_sha256: str, expected_ref: str) -> list[str]:
    errs: list[str] = []
    if not os.path.isfile(receipt_path):
        return [f"seal receipt missing: {receipt_path}"]
    got_sha = file_sha256(receipt_path)
    if got_sha != expected_sha256:
        return [f"seal receipt hash mismatch: {got_sha} != {expected_sha256}"]
    try:
        rec = strict_json_load_file(receipt_path)
    except ValueError as exc:
        return [f"seal receipt invalid JSON: {exc}"]
    req = {
        "schema_version",
        "receipt_type",
        "dataset_name",
        "protocol_sha256",
        "canonical_catalog_sha256",
        "approved",
        "approver_id",
        "approval_ref",
    }
    if not isinstance(rec, dict) or set(rec.keys()) != req:
        return ["seal receipt schema key mismatch"]
    if rec["schema_version"] != "track_b_dev_v1_seal_auth_v1":
        errs.append("seal receipt: invalid schema_version")
    if rec["receipt_type"] != "TRACK_B_DEV_V1_SEAL_AUTHORIZATION":
        errs.append("seal receipt: invalid receipt_type")
    if rec["dataset_name"] != "TRACK_B_DEV_V1":
        errs.append("seal receipt: dataset_name must be TRACK_B_DEV_V1")
    if rec["protocol_sha256"] != PINNED_PROTOCOL_REV2_SHA256:
        errs.append("seal receipt: protocol_sha256 mismatch")
    if rec["canonical_catalog_sha256"] != PINNED_CATALOG_SHA256:
        errs.append("seal receipt: canonical_catalog_sha256 mismatch")
    if rec["approved"] is not True:
        errs.append("seal receipt: approved must be True")
    if not isinstance(rec["approver_id"], str) or not ACTOR_ID_RE.match(rec["approver_id"]):
        errs.append("seal receipt: invalid approver_id")
    ref = rec["approval_ref"]
    if not isinstance(ref, str) or len(ref.strip()) < 5 or ref.strip().upper().startswith("PENDING"):
        errs.append("seal receipt: invalid/pending approval_ref")
    elif ref != expected_ref:
        errs.append(f"seal receipt: approval_ref {ref!r} != manifest seal_approval_ref {expected_ref!r}")
    return errs


def validate_dataset(
    prompts_path: str,
    labels_path: str,
    *,
    mode: str = "draft",
    manifest_path: str | None = None,
    dispositions_path: str | None = None,
    catalog_path: str | None = None,
    historical_prompt_paths: list[str] | None = None,
    historical_overlap_auth_path: str | None = None,
    synthetic_allowlist: SyntheticHistoricalAllowlist | None = None,
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    if mode not in VALID_MODES:
        return {
            "valid": False,
            "mode": mode,
            "seal_verified": False,
            "evaluation_authorized": False,
            "governance_notice": GOVERNANCE_NOTICE,
            "errors": [f"Invalid mode {mode!r}; expected one of {VALID_MODES}"],
            "warnings": [],
            "counts": {},
            "flagged_near_duplicates": [],
            "historical_overlaps": [],
        }

    # Pre-check symlinks on input data paths
    try:
        _check_no_symlinks(prompts_path, "Prompts file")
        _check_no_symlinks(labels_path, "Labels file")
        if manifest_path:
            _check_no_symlinks(manifest_path, "Manifest file")
        if dispositions_path:
            _check_no_symlinks(dispositions_path, "Dispositions file")
    except PermissionError as exc:
        return {
            "valid": False,
            "mode": mode,
            "seal_verified": False,
            "evaluation_authorized": False,
            "governance_notice": GOVERNANCE_NOTICE,
            "errors": [str(exc)],
            "warnings": [],
            "counts": {},
            "flagged_near_duplicates": [],
            "historical_overlaps": [],
        }

    if mode == "empty-template":
        p_size = os.path.getsize(prompts_path)
        l_size = os.path.getsize(labels_path)
        if p_size != 0:
            errors.append(f"Empty template prompts file must be 0 bytes (found {p_size})")
        if l_size != 0:
            errors.append(f"Empty template labels file must be 0 bytes (found {l_size})")
        if dispositions_path is not None:
            disp_map, d_errs = _load_and_validate_dispositions(dispositions_path)
            errors.extend(d_errs)
            if disp_map:
                errors.append("Empty template dispositions must have 0 items")
        if manifest_path:
            man = strict_json_load_file(manifest_path)
            errors.extend(_validate_manifest_structure(man))
            if isinstance(man, dict):
                if man.get("status") != "TEMPLATE_UNSEALED":
                    errors.append(f"Template manifest status must be TEMPLATE_UNSEALED (got {man.get('status')!r})")
                for fkey in ("prompts_file", "labels_file", "dispositions_file"):
                    if isinstance(man.get(fkey), dict) and man[fkey].get("sha256") != "PENDING_AUTHORING":
                        errors.append(f"Template manifest {fkey}.sha256 must be PENDING_AUTHORING")
                auth = man.get("authorization_records", {})
                if isinstance(auth, dict):
                    for k in ("authoring_approval_ref", "annotation_approval_ref", "seal_approval_ref"):
                        if auth.get(k) != "PENDING_HUMAN_APPROVAL":
                            errors.append(f"Template manifest authorization_records.{k} must be PENDING_HUMAN_APPROVAL")
        return {
            "valid": len(errors) == 0,
            "mode": mode,
            "seal_verified": False,
            "evaluation_authorized": False,
            "governance_notice": GOVERNANCE_NOTICE,
            "errors": errors,
            "warnings": warnings,
            "counts": {"prompts": p_size, "labels": l_size},
            "flagged_near_duplicates": [],
            "historical_overlaps": [],
        }

    try:
        canonical_skills = load_canonical_skills(catalog_path=catalog_path, verify_hash=True)
    except Exception as exc:
        return {
            "valid": False,
            "mode": mode,
            "seal_verified": False,
            "evaluation_authorized": False,
            "governance_notice": GOVERNANCE_NOTICE,
            "errors": [str(exc)],
            "warnings": [],
            "counts": {},
            "flagged_near_duplicates": [],
            "historical_overlaps": [],
        }

    try:
        p_rows = _read_jsonl(prompts_path)
        l_rows = _read_jsonl(labels_path)
    except ValueError as exc:
        return {
            "valid": False,
            "mode": mode,
            "seal_verified": False,
            "evaluation_authorized": False,
            "governance_notice": GOVERNANCE_NOTICE,
            "errors": [str(exc)],
            "warnings": [],
            "counts": {},
            "flagged_near_duplicates": [],
            "historical_overlaps": [],
        }

    if not p_rows or not l_rows:
        errors.append("Prompts and labels cannot be empty outside --mode empty-template")

    p_by_id: dict[str, dict] = {}
    for idx, rec in enumerate(p_rows, 1):
        errors.extend(validate_prompt_record(rec, idx))
        pid = rec.get("id")
        if isinstance(pid, str):
            if pid in p_by_id:
                errors.append(f"Duplicate prompt id: {pid}")
            p_by_id[pid] = rec

    l_by_id: dict[str, dict] = {}
    for idx, rec in enumerate(l_rows, 1):
        errors.extend(validate_label_record(rec, idx, canonical_skills, mode=mode))
        pid = rec.get("id")
        if isinstance(pid, str):
            if pid in l_by_id:
                errors.append(f"Duplicate label id: {pid}")
            l_by_id[pid] = rec

    missing_labels = sorted(set(p_by_id.keys()) - set(l_by_id.keys()))
    extra_labels = sorted(set(l_by_id.keys()) - set(p_by_id.keys()))
    if missing_labels:
        errors.append(f"Prompts missing matching labels ({len(missing_labels)}): {missing_labels[:5]}")
    if extra_labels:
        errors.append(f"Labels missing matching prompts ({len(extra_labels)}): {extra_labels[:5]}")

    # Cross-record consistency + FDEV-03 role separation across author/annotators/adjudicator
    counts = {
        "total": len(p_by_id),
        "negative_ordinary": 0,
        "negative_hard_technical": 0,
        "required_single": 0,
        "required_multi": 0,
        "required_multi_three_plus": 0,
        "capability_gap": 0,
        "cross_provider_edge": 0,
    }
    for pid in sorted(set(p_by_id.keys()) & set(l_by_id.keys())):
        pr = p_by_id[pid]
        lb = l_by_id[pid]
        for field in ("dataset", "primary_partition", "negative_subtype", "task_count"):
            if pr.get(field) != lb.get(field):
                errors.append(f"Cross-file mismatch [{pid}].{field}: prompt={pr.get(field)!r} label={lb.get(field)!r}")

        # FDEV-03 actor separation
        author_id = pr.get("author_id")
        ann_a_id = lb.get("annotator_a", {}).get("annotator_id") if isinstance(lb.get("annotator_a"), dict) else None
        ann_b_id = lb.get("annotator_b", {}).get("annotator_id") if isinstance(lb.get("annotator_b"), dict) else None
        adj_id = lb.get("adjudicator_id")
        if author_id and ann_a_id and author_id == ann_a_id:
            errors.append(f"Role separation violation [{pid}]: author_id cannot equal annotator_a.annotator_id ({author_id!r})")
        if author_id and ann_b_id and author_id == ann_b_id:
            errors.append(f"Role separation violation [{pid}]: author_id cannot equal annotator_b.annotator_id ({author_id!r})")
        if author_id and adj_id and author_id == adj_id:
            errors.append(f"Role separation violation [{pid}]: author_id cannot equal adjudicator_id ({author_id!r})")

        cat = pr.get("primary_partition")
        sub = pr.get("negative_subtype")
        tcnt = pr.get("task_count", 0)
        if cat == "NEGATIVE_CONTROL":
            if sub == "ORDINARY":
                counts["negative_ordinary"] += 1
            elif sub == "HARD_TECHNICAL":
                counts["negative_hard_technical"] += 1
        elif cat == "REQUIRED_SINGLE":
            counts["required_single"] += 1
        elif cat == "REQUIRED_MULTI":
            counts["required_multi"] += 1
            if _is_int(tcnt) and tcnt >= 3:
                counts["required_multi_three_plus"] += 1
        elif cat == "CAPABILITY_GAP":
            counts["capability_gap"] += 1
        elif cat == "CROSS_PROVIDER_EDGE":
            counts["cross_provider_edge"] += 1

    if mode in ("full", "seal"):
        checks = [
            ("total", 400),
            ("negative_ordinary", 60),
            ("negative_hard_technical", 60),
            ("required_single", 100),
            ("required_multi", 100),
            ("capability_gap", 50),
            ("cross_provider_edge", 30),
        ]
        for k, exp in checks:
            if counts[k] != exp:
                errors.append(f"Population quota mismatch for {k}: found {counts[k]}, expected {exp}")
        if counts["required_multi_three_plus"] < 40:
            errors.append(
                f"REQUIRED_MULTI 3+-task quota shortfall: found {counts['required_multi_three_plus']}, required >= 40"
            )

    # Exact duplicate rejection + Trigram Jaccard >= 0.80 detection
    seen_exact: dict[str, str] = {}
    prompt_items: list[tuple[str, str, set[str]]] = []
    for pid, pr in sorted(p_by_id.items()):
        txt = pr.get("prompt", "")
        if not isinstance(txt, str):
            continue
        norm = normalize_text_exact(txt)
        if norm in seen_exact:
            errors.append(f"Exact normalized duplicate between {seen_exact[norm]} and {pid}")
        else:
            seen_exact[norm] = pid
        prompt_items.append((pid, txt, char_trigrams(txt)))

    flagged_near_dups: list[dict[str, Any]] = []
    active_flagged_pairs: dict[tuple[str, str, str], tuple[str, str, float]] = {}
    for i in range(len(prompt_items)):
        id_i, txt_i, tg_i = prompt_items[i]
        for j in range(i + 1, len(prompt_items)):
            id_j, txt_j, tg_j = prompt_items[j]
            sim = trigram_jaccard(tg_i, tg_j)
            if sim >= 0.80:
                scope, pa, pb, ha, hb = _canonical_pair("INTRA_DATASET", id_i, txt_i, id_j, txt_j)
                rec_info = {
                    "scope": scope,
                    "id_a": pa,
                    "id_b": pb,
                    "prompt_a_sha256": ha,
                    "prompt_b_sha256": hb,
                    "trigram_jaccard": round(sim, 6),
                }
                flagged_near_dups.append(rec_info)
                active_flagged_pairs[(scope, pa, pb)] = (ha, hb, sim)

    # Authorized historical overlap screening (FDEV-04)
    historical_overlaps: list[dict[str, Any]] = []
    if historical_prompt_paths:
        try:
            verified_hist = verify_allowlisted_historical_paths(
                historical_prompt_paths,
                historical_overlap_auth_path=historical_overlap_auth_path,
                synthetic_allowlist=synthetic_allowlist,
                forbid_synthetic=(mode == "seal"),
            )
            hist_items: list[tuple[str, str, str, set[str]]] = []
            for hp in verified_hist:
                for line_no, hrow in enumerate(_read_jsonl(hp), 1):
                    htxt = hrow.get("prompt", "")
                    if isinstance(htxt, str) and htxt.strip():
                        hid = hrow.get("id") or f"{os.path.basename(hp)}:L{line_no}"
                        hist_items.append((hid, normalize_text_exact(htxt), htxt, char_trigrams(htxt)))

            hist_exact_map = {hnorm: (hid, htxt) for hid, hnorm, htxt, _ in hist_items}
            for pid, ptxt, ptg in prompt_items:
                pnorm = normalize_text_exact(ptxt)
                if pnorm in hist_exact_map:
                    hid, _ = hist_exact_map[pnorm]
                    errors.append(f"Historical exact normalized duplicate: {pid} == historical {hid}")
                for hid, _, htxt, htg in hist_items:
                    sim = trigram_jaccard(ptg, htg)
                    if sim >= 0.80:
                        scope, pa, pb, ha, hb = _canonical_pair("HISTORICAL_OVERLAP", pid, ptxt, hid, htxt)
                        rec_info = {
                            "scope": scope,
                            "id_a": pa,
                            "id_b": pb,
                            "prompt_a_sha256": ha,
                            "prompt_b_sha256": hb,
                            "trigram_jaccard": round(sim, 6),
                        }
                        historical_overlaps.append(rec_info)
                        active_flagged_pairs[(scope, pa, pb)] = (ha, hb, sim)
        except Exception as exc:
            errors.append(f"Historical overlap security check failed: {exc}")

    # Load dispositions if supplied (or resolved from manifest in seal mode)
    resolved_disp_path = dispositions_path
    man: Any = None
    manifest_dir: str | None = None
    if manifest_path:
        try:
            man = strict_json_load_file(manifest_path)
            manifest_dir = os.path.dirname(os.path.realpath(manifest_path))
        except Exception as exc:
            errors.append(f"manifest parse failure: {exc}")
            man = None

    if man is not None:
        errors.extend(_validate_manifest_structure(man))
        if isinstance(man, dict) and isinstance(man.get("dispositions_file"), dict) and resolved_disp_path is None:
            d_rel = man["dispositions_file"].get("path")
            if isinstance(d_rel, str) and manifest_dir:
                try:
                    cand = _resolve_manifest_child(manifest_dir, d_rel, "dispositions_file")
                    if os.path.isfile(cand):
                        resolved_disp_path = cand
                except Exception as exc:
                    if mode == "seal":
                        errors.append(str(exc))

    dispositions_by_pair: dict[tuple[str, str, str], dict] = {}
    if resolved_disp_path is not None:
        dispositions_by_pair, disp_errs = _load_and_validate_dispositions(resolved_disp_path)
        errors.extend(disp_errs)

    # Check active near-duplicate pairs against dispositions
    unresolved_pairs: list[dict[str, Any]] = []
    for pkey, (ha, hb, sim) in sorted(active_flagged_pairs.items()):
        disp = dispositions_by_pair.get(pkey)
        if disp is None:
            unresolved_pairs.append({"scope": pkey[0], "id_a": pkey[1], "id_b": pkey[2], "trigram_jaccard": round(sim, 6)})
            if mode == "seal":
                errors.append(
                    f"Unresolved near-duplicate pair requires hash-bound disposition before seal: {pkey[0]} {pkey[1]} vs {pkey[2]} (J3={sim:.3f})"
                )
            else:
                warnings.append(
                    f"Near-duplicate requires human disposition before seal: {pkey[0]} {pkey[1]} vs {pkey[2]} (J3={sim:.3f})"
                )
        else:
            if disp["prompt_a_sha256"] != ha or disp["prompt_b_sha256"] != hb:
                msg = (
                    f"Stale disposition hash mismatch for {pkey[0]} {pkey[1]} vs {pkey[2]}: "
                    "prompt text changed after review; re-review required"
                )
                if mode == "seal":
                    errors.append(msg)
                else:
                    warnings.append(msg)

    # Reject unused/stale dispositions whose pair is no longer flagged >= 0.80
    for dkey in sorted(dispositions_by_pair.keys()):
        if dkey not in active_flagged_pairs:
            # Skip historical-scope stale check only when historical overlap wasn't run in draft mode;
            # in seal mode, require dispositions to match active flagged pairs!
            if dkey[0] == "HISTORICAL_OVERLAP" and not historical_prompt_paths and mode != "seal":
                continue
            msg = f"Stale/orphaned disposition does not correspond to any active J3 >= 0.80 pair: {dkey}"
            if mode == "seal":
                errors.append(msg)
            else:
                warnings.append(msg)

    # Strict cryptographic & authorization verification in seal mode (FDEV-01)
    seal_verified = False
    if mode == "seal":
        if synthetic_allowlist is not None:
            errors.append("Seal mode rejects synthetic historical allowlists.")
        if not manifest_path or man is None or not manifest_dir:
            errors.append("Seal mode strictly requires --manifest <dataset_manifest.json>.")
        elif isinstance(man, dict):
            if man.get("status") != "SEALED_FOR_AUTHORIZED_EVALUATION":
                errors.append(f"Manifest status must be SEALED_FOR_AUTHORIZED_EVALUATION (got {man.get('status')!r})")

            # Verify prompts_file & labels_file integrity + path binding
            for fkey, actual_path, actual_count in (
                ("prompts_file", prompts_path, len(p_rows)),
                ("labels_file", labels_path, len(l_rows)),
            ):
                fmeta = man.get(fkey, {})
                if not isinstance(fmeta, dict):
                    continue
                try:
                    exp_path = _resolve_manifest_child(manifest_dir, fmeta["path"], fkey)
                    if os.path.realpath(actual_path) != exp_path:
                        errors.append(f"manifest {fkey}.path resolves to {exp_path} != validated {os.path.realpath(actual_path)}")
                except Exception as exc:
                    errors.append(str(exc))
                if not HEX64_RE.match(str(fmeta.get("sha256", ""))):
                    errors.append(f"manifest {fkey}.sha256 must be valid 64-hex SHA-256 (not PENDING_AUTHORING)")
                else:
                    got_sha = file_sha256(actual_path)
                    if got_sha != fmeta["sha256"]:
                        errors.append(f"manifest {fkey}.sha256 mismatch: {got_sha} != {fmeta['sha256']}")
                got_bytes = os.path.getsize(actual_path)
                if got_bytes != fmeta.get("bytes"):
                    errors.append(f"manifest {fkey}.bytes mismatch: {got_bytes} != {fmeta.get('bytes')!r}")
                if actual_count != fmeta.get("record_count"):
                    errors.append(f"manifest {fkey}.record_count mismatch: {actual_count} != {fmeta.get('record_count')!r}")

            # Verify dispositions_file integrity + path binding
            dfmeta = man.get("dispositions_file", {})
            if not resolved_disp_path:
                errors.append("Seal mode requires valid dispositions_file in manifest or --dispositions.")
            elif isinstance(dfmeta, dict):
                try:
                    exp_dpath = _resolve_manifest_child(manifest_dir, dfmeta["path"], "dispositions_file")
                    if os.path.realpath(resolved_disp_path) != exp_dpath:
                        errors.append("manifest dispositions_file.path does not match validated dispositions file")
                except Exception as exc:
                    errors.append(str(exc))
                if not HEX64_RE.match(str(dfmeta.get("sha256", ""))):
                    errors.append("manifest dispositions_file.sha256 must be valid 64-hex SHA-256")
                else:
                    got_dsha = file_sha256(resolved_disp_path)
                    if got_dsha != dfmeta["sha256"]:
                        errors.append(f"manifest dispositions_file.sha256 mismatch: {got_dsha} != {dfmeta['sha256']}")
                if os.path.getsize(resolved_disp_path) != dfmeta.get("bytes"):
                    errors.append("manifest dispositions_file.bytes mismatch")
                if len(dispositions_by_pair) != dfmeta.get("disposition_count"):
                    errors.append("manifest dispositions_file.disposition_count mismatch")

            # Verify authorization records & cryptographic seal authorization receipt
            auth = man.get("authorization_records", {})
            if isinstance(auth, dict):
                for rk in ("authoring_approval_ref", "annotation_approval_ref", "seal_approval_ref"):
                    rv = auth.get(rk, "")
                    if not isinstance(rv, str) or len(rv.strip()) < 5 or rv.strip().upper().startswith("PENDING"):
                        errors.append(f"manifest authorization_records.{rk} must be approved reference (got {rv!r})")
                s_rpath = auth.get("seal_authorization_receipt_path")
                s_rsha = auth.get("seal_authorization_receipt_sha256")
                if not isinstance(s_rpath, str) or not isinstance(s_rsha, str) or not HEX64_RE.match(s_rsha):
                    errors.append("manifest seal_authorization_receipt_path and seal_authorization_receipt_sha256 are required in seal mode")
                else:
                    try:
                        rec_real = _resolve_manifest_child(manifest_dir, s_rpath, "seal_authorization_receipt_path")
                        errors.extend(_verify_seal_authorization_receipt(rec_real, s_rsha, str(auth.get("seal_approval_ref", ""))))
                    except Exception as exc:
                        errors.append(str(exc))

            # If historical screening was marked executed, enforce auth receipt match & run consistency
            hmeta = man.get("historical_overlap_screening", {})
            if isinstance(hmeta, dict) and hmeta.get("executed") is True:
                h_rpath = hmeta.get("authorization_receipt_path")
                h_rsha = hmeta.get("authorization_receipt_sha256")
                if not isinstance(h_rpath, str) or not isinstance(h_rsha, str) or not HEX64_RE.match(h_rsha):
                    errors.append("manifest historical_overlap_screening requires receipt path & sha256 when executed=true")
                else:
                    try:
                        hrec_real = _resolve_manifest_child(manifest_dir, h_rpath, "historical_overlap_auth")
                        if file_sha256(hrec_real) != h_rsha:
                            errors.append("manifest historical_overlap_screening receipt sha256 mismatch")
                        if not historical_prompt_paths or not historical_overlap_auth_path or os.path.realpath(historical_overlap_auth_path) != hrec_real:
                            errors.append(
                                "Seal mode with historical_overlap_screening.executed=true requires running --check-historical-overlap with matching --historical-overlap-auth receipt"
                            )
                    except Exception as exc:
                        errors.append(str(exc))

        if len(errors) == 0:
            seal_verified = True

    return {
        "valid": len(errors) == 0,
        "mode": mode,
        "seal_verified": seal_verified,
        "evaluation_authorized": seal_verified,
        "governance_notice": GOVERNANCE_NOTICE,
        "errors": errors,
        "warnings": warnings,
        "counts": counts,
        "flagged_near_duplicates": flagged_near_dups,
        "historical_overlaps": historical_overlaps,
        "unresolved_near_duplicate_count": len(unresolved_pairs),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Validate TRACK_B_DEV_V1 dataset artifacts (Revision 2)")
    ap.add_argument("--mode", required=True, choices=VALID_MODES, help="Validation lifecycle mode")
    ap.add_argument("--prompts", required=True, help="Path to prompts JSONL")
    ap.add_argument("--labels", required=True, help="Path to labels JSONL")
    ap.add_argument("--manifest", default=None, help="Path to dataset manifest JSON (required for --mode seal)")
    ap.add_argument("--dispositions", default=None, help="Path to near-duplicate dispositions JSON")
    ap.add_argument("--catalog", default=None, help="Override path to canonical 95-skill catalog JSON")
    ap.add_argument(
        "--check-historical-overlap",
        nargs="*",
        default=None,
        help="Authorized historical dev prompt JSONL files only",
    )
    ap.add_argument(
        "--historical-overlap-auth",
        default=None,
        help="Path to signed historical overlap authorization receipt JSON",
    )
    args = ap.parse_args()

    report = validate_dataset(
        args.prompts,
        args.labels,
        mode=args.mode,
        manifest_path=args.manifest,
        dispositions_path=args.dispositions,
        catalog_path=args.catalog,
        historical_prompt_paths=args.check_historical_overlap,
        historical_overlap_auth_path=args.historical_overlap_auth,
    )
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["valid"] else 1)


if __name__ == "__main__":
    main()
