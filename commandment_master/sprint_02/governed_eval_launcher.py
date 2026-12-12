#!/usr/bin/env python3
"""Workstream B (P5-LAUNCHER-01) — Hardened Governed Evaluation Launcher.

Standard-library-only fail-closed launcher closing PREF-01 through PREF-05:
- PREF-01: Independently pinned governance trust root + external HMAC verification.
  Never trusts caller booleans, legacy validator flags, or candidate-resident files.
- PREF-02: Complete canonical schema, category, strata, annotation, duplicate-key,
  non-finite JSON constant, and near-duplicate disposition validation from hashed bytes.
- PREF-03: Single-read raw-byte hashing returning a deeply immutable in-memory
  ExecutableDatasetSnapshot passed directly to the runner (no post-read disk I/O).
- PREF-04: Transactional SQLite (`BEGIN EXCLUSIVE`) concurrency-safe persistent single-use
  execution permission consumption separated from reusable seal verification.
- PREF-05: Authenticated historical screening evidence bound to exact candidate prompt/
  disposition hashes and all pinned canonical historical dev file hashes (or external
  human-signed waiver inside seal trust anchor).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import hmac
import json
import math
import os
from pathlib import Path
import re
import sqlite3
from types import MappingProxyType
from typing import Any, Callable


HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
ACTOR_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{2,63}$")
PROMPT_ID_RE = re.compile(r"^TBDEV1-(NEG-ORD|NEG-HARD|SGL|MLT|GAP|XPR)-[0-9]{3}$")
SCENARIO_GROUP_RE = re.compile(r"^[a-z0-9][a-z0-9_]{2,63}$")

RESTRICTED_PATH_TOKENS: tuple[str, ...] = (
    "confirmation",
    "writex",
    "dev_extension",
    "dev-extension",
    "blind",
    "quarantine",
    "fresh_dev_v1/",
    "fresh_dev_v1\\",
)

VALID_PARTITIONS = frozenset({
    "NEGATIVE_CONTROL",
    "REQUIRED_SINGLE",
    "REQUIRED_MULTI",
    "CAPABILITY_GAP",
    "CROSS_PROVIDER_EDGE",
})
VALID_NEG_SUBTYPES = frozenset({"ORDINARY", "HARD_TECHNICAL", "NONE"})
VALID_ADJUDICATION_STATUS = frozenset({"AGREE_UNANIMOUS", "ADJUDICATED"})

PROMPT_REQUIRED_KEYS = frozenset({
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
})

LABEL_REQUIRED_KEYS = frozenset({
    "id",
    "dataset",
    "primary_partition",
    "negative_subtype",
    "task_count",
    "required_skill_ids",
    "acceptable_alternatives",
    "annotator_a",
    "annotator_b",
    "adjudication_status",
    "adjudicator_id",
    "adjudication_rationale",
    "ambiguity_flag",
})

ANNOTATOR_REQUIRED_KEYS = frozenset({
    "annotator_id",
    "primary_partition",
    "negative_subtype",
    "task_count",
    "required_skill_ids",
    "acceptable_alternatives",
})

PARTITION_PREFIX = {
    ("NEGATIVE_CONTROL", "ORDINARY"): "TBDEV1-NEG-ORD-",
    ("NEGATIVE_CONTROL", "HARD_TECHNICAL"): "TBDEV1-NEG-HARD-",
    ("REQUIRED_SINGLE", "NONE"): "TBDEV1-SGL-",
    ("REQUIRED_MULTI", "NONE"): "TBDEV1-MLT-",
    ("CAPABILITY_GAP", "NONE"): "TBDEV1-GAP-",
    ("CROSS_PROVIDER_EDGE", "NONE"): "TBDEV1-XPR-",
}


@dataclass(frozen=True)
class QuotaSpec:
    total: int = 400
    negative_ordinary: int = 60
    negative_hard_technical: int = 60
    required_single: int = 100
    required_multi: int = 100
    required_multi_three_plus: int = 40
    capability_gap: int = 50
    cross_provider_edge: int = 30


PRODUCTION_QUOTAS = QuotaSpec()


@dataclass(frozen=True)
class FrozenPromptRecord:
    prompt_id: str
    dataset: str
    primary_partition: str
    negative_subtype: str
    task_count: int
    scenario_group: str
    author_id: str
    prompt_text: str


@dataclass(frozen=True)
class FrozenLabelRecord:
    prompt_id: str
    dataset: str
    primary_partition: str
    negative_subtype: str
    task_count: int
    required_skill_ids: tuple[str, ...]
    acceptable_alternatives: tuple[str, ...]
    adjudication_status: str
    ambiguity_flag: bool


@dataclass(frozen=True)
class ExecutableDatasetSnapshot:
    prompts_sha256: str
    labels_sha256: str
    dispositions_sha256: str
    manifest_sha256: str
    protocol_sha256: str
    catalog_sha256: str
    prompts: tuple[FrozenPromptRecord, ...]
    labels_by_id: Any  # MappingProxyType[str, FrozenLabelRecord]
    counts: Any  # MappingProxyType[str, int]


def _is_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def strict_json_loads(raw_text: str) -> Any:
    """Parse JSON while rejecting duplicate keys and NaN/Infinity constants."""

    def _reject_dups(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        obj: dict[str, Any] = {}
        for k, v in pairs:
            if k in obj:
                raise ValueError(f"Duplicate JSON key rejected: {k!r}")
            obj[k] = v
        return obj

    def _reject_nonfinite(token: str) -> Any:
        raise ValueError(f"Non-finite JSON constant rejected: {token!r}")

    return json.loads(raw_text, object_pairs_hook=_reject_dups, parse_constant=_reject_nonfinite)


def check_safe_path(path_str: str, label: str, *, block_restricted: bool = True) -> str:
    if not isinstance(path_str, str) or not path_str.strip():
        raise PermissionError(f"{label}: empty path")
    p_obj = Path(path_str)
    if ".." in p_obj.parts:
        raise PermissionError(f"{label}: path traversal '..' forbidden ({path_str})")
    if block_restricted:
        low = path_str.lower()
        for tok in RESTRICTED_PATH_TOKENS:
            if tok in low:
                raise PermissionError(f"{label}: restricted/quarantined token {tok!r} forbidden ({path_str})")
    abs_p = Path(os.path.abspath(path_str))
    for anc in (abs_p, *abs_p.parents):
        if anc.exists() and anc.is_symlink():
            raise PermissionError(f"{label}: symlink forbidden at {anc}")
    return os.path.realpath(path_str)


def assert_outside_candidate(target_real: str, candidate_dir_real: str, label: str) -> None:
    try:
        if os.path.commonpath([candidate_dir_real, target_real]) == candidate_dir_real:
            raise PermissionError(f"Trust boundary violation: {label} sits inside candidate directory")
    except ValueError:
        pass


def read_once_bytes_sha256(path_str: str, label: str, *, block_restricted: bool = True) -> tuple[str, bytes, str]:
    real_p = check_safe_path(path_str, label, block_restricted=block_restricted)
    if not os.path.isfile(real_p):
        raise FileNotFoundError(f"{label} missing on disk: {real_p}")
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
    norm = _normalize_exact(text)
    if len(norm) < 3:
        return {norm} if norm else set()
    return {norm[i : i + 3] for i in range(len(norm) - 2)}


def _trigram_jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _validate_single_annotator(ann: Any, who: str, pid: str, canonical_skills: frozenset[str], errs: list[str]) -> None:
    if not isinstance(ann, dict):
        errs.append(f"{pid}.{who}: must be JSON object")
        return
    missing = sorted(ANNOTATOR_REQUIRED_KEYS - set(ann.keys()))
    if missing:
        errs.append(f"{pid}.{who}: missing keys {missing}")
        return
    aid = ann.get("annotator_id")
    if not isinstance(aid, str) or not ACTOR_ID_RE.match(aid):
        errs.append(f"{pid}.{who}.annotator_id invalid: {aid!r}")
    if ann.get("primary_partition") not in VALID_PARTITIONS:
        errs.append(f"{pid}.{who}.primary_partition invalid")
    if ann.get("negative_subtype") not in VALID_NEG_SUBTYPES:
        errs.append(f"{pid}.{who}.negative_subtype invalid")
    if not _is_int(ann.get("task_count")) or ann["task_count"] < 0:
        errs.append(f"{pid}.{who}.task_count must be non-negative int")
    for field in ("required_skill_ids", "acceptable_alternatives"):
        vals = ann.get(field)
        if not isinstance(vals, list) or len(vals) != len(set(vals)):
            errs.append(f"{pid}.{who}.{field} must be duplicate-free list")
        else:
            for sid in vals:
                if sid not in canonical_skills:
                    errs.append(f"{pid}.{who}.{field}: non-canonical skill_id {sid!r}")
    if isinstance(ann.get("required_skill_ids"), list) and isinstance(ann.get("acceptable_alternatives"), list):
        if set(ann["required_skill_ids"]) & set(ann["acceptable_alternatives"]):
            errs.append(f"{pid}.{who}: acceptable_alternatives must be disjoint from required_skill_ids")


def _load_and_validate_snapshot(
    *,
    candidate_dir_real: str,
    prompts_path: str,
    labels_path: str,
    dispositions_path: str,
    manifest_path: str,
    pinned_protocol_sha256: str,
    pinned_catalog_sha256: str,
    canonical_skill_ids: frozenset[str],
    quotas: QuotaSpec,
) -> tuple[ExecutableDatasetSnapshot | None, list[str], list[str]]:
    """PREF-02 & PREF-03: Single-read byte hash -> complete schema/quota/annotation validation -> immutable snapshot."""
    i_errs: list[str] = []
    s_errs: list[str] = []

    p_real, p_bytes, p_sha = read_once_bytes_sha256(prompts_path, "prompts_file")
    l_real, l_bytes, l_sha = read_once_bytes_sha256(labels_path, "labels_file")
    d_real, d_bytes, d_sha = read_once_bytes_sha256(dispositions_path, "dispositions_file")
    m_real, m_bytes, m_sha = read_once_bytes_sha256(manifest_path, "manifest_file")

    for lbl, rp in (("prompts", p_real), ("labels", l_real), ("dispositions", d_real), ("manifest", m_real)):
        if os.path.commonpath([candidate_dir_real, rp]) != candidate_dir_real:
            i_errs.append(f"{lbl} escapes candidate directory")

    try:
        man = strict_json_loads(m_bytes.decode("utf-8"))
        if not isinstance(man, dict):
            i_errs.append("manifest must be JSON object")
            man = {}
    except Exception as exc:
        i_errs.append(f"manifest parse error: {exc}")
        man = {}

    if man.get("status") != "SEALED_FOR_AUTHORIZED_EVALUATION":
        i_errs.append(f"manifest status must be SEALED_FOR_AUTHORIZED_EVALUATION (got {man.get('status')!r})")
    if man.get("protocol_sha256") != pinned_protocol_sha256:
        i_errs.append("manifest protocol_sha256 != trusted governance protocol_sha256")
    if man.get("canonical_catalog_sha256") != pinned_catalog_sha256:
        i_errs.append("manifest canonical_catalog_sha256 != trusted governance catalog_sha256")

    auth_rec = man.get("authorization_records", {})
    if not isinstance(auth_rec, dict):
        i_errs.append("manifest missing authorization_records")
    else:
        for rk in ("authoring_approval_ref", "annotation_approval_ref", "seal_approval_ref"):
            rv = str(auth_rec.get(rk, ""))
            if len(rv.strip()) < 5 or rv.strip().upper().startswith("PENDING"):
                i_errs.append(f"manifest authorization_records.{rk} invalid/pending: {rv!r}")

    p_rows: list[dict[str, Any]] = []
    l_rows: list[dict[str, Any]] = []
    try:
        for idx, line in enumerate(p_bytes.decode("utf-8").splitlines(), 1):
            if line.strip():
                rec = strict_json_loads(line)
                if not isinstance(rec, dict):
                    s_errs.append(f"prompt line {idx} not JSON object")
                else:
                    p_rows.append(rec)
    except Exception as exc:
        s_errs.append(f"prompts parse error: {exc}")

    try:
        for idx, line in enumerate(l_bytes.decode("utf-8").splitlines(), 1):
            if line.strip():
                rec = strict_json_loads(line)
                if not isinstance(rec, dict):
                    s_errs.append(f"label line {idx} not JSON object")
                else:
                    l_rows.append(rec)
    except Exception as exc:
        s_errs.append(f"labels parse error: {exc}")

    try:
        disp_obj = strict_json_loads(d_bytes.decode("utf-8"))
        if not isinstance(disp_obj, dict) or not isinstance(disp_obj.get("dispositions"), list):
            s_errs.append("dispositions file must contain a list under 'dispositions'")
            disp_list: list[Any] = []
        else:
            disp_list = disp_obj["dispositions"]
    except Exception as exc:
        s_errs.append(f"dispositions parse error: {exc}")
        disp_list = []

    for fkey, real_b, real_sha, rec_cnt in (
        ("prompts_file", p_bytes, p_sha, len(p_rows)),
        ("labels_file", l_bytes, l_sha, len(l_rows)),
        ("dispositions_file", d_bytes, d_sha, len(disp_list)),
    ):
        fm = man.get(fkey)
        if not isinstance(fm, dict):
            i_errs.append(f"manifest missing {fkey}")
            continue
        if fm.get("sha256") != real_sha:
            i_errs.append(f"manifest {fkey}.sha256 mismatch")
        if fm.get("bytes") != len(real_b):
            i_errs.append(f"manifest {fkey}.bytes mismatch")
        cnt_key = "disposition_count" if fkey == "dispositions_file" else "record_count"
        if fm.get(cnt_key) != rec_cnt:
            i_errs.append(f"manifest {fkey}.{cnt_key} mismatch")

    p_by_id: dict[str, dict[str, Any]] = {}
    for rec in p_rows:
        pid = rec.get("id")
        if not isinstance(pid, str) or not PROMPT_ID_RE.match(pid):
            s_errs.append(f"invalid prompt id: {pid!r}")
            continue
        if pid in p_by_id:
            s_errs.append(f"duplicate prompt id: {pid}")
            continue
        missing = sorted(PROMPT_REQUIRED_KEYS - set(rec.keys()))
        if missing:
            s_errs.append(f"prompt {pid} missing required keys: {missing}")
        cat = rec.get("primary_partition")
        sub = rec.get("negative_subtype")
        tcnt = rec.get("task_count")
        if (cat, sub) not in PARTITION_PREFIX or not pid.startswith(PARTITION_PREFIX[(cat, sub)]):
            s_errs.append(f"prompt {pid}: invalid partition/subtype ({cat!r}, {sub!r})")
        if not _is_int(tcnt):
            s_errs.append(f"prompt {pid}: task_count must be integer")
        else:
            if cat == "NEGATIVE_CONTROL" and tcnt != 0:
                s_errs.append(f"prompt {pid}: NEGATIVE_CONTROL task_count must be 0")
            elif cat == "REQUIRED_SINGLE" and tcnt != 1:
                s_errs.append(f"prompt {pid}: REQUIRED_SINGLE task_count must be 1")
            elif cat == "REQUIRED_MULTI" and tcnt < 2:
                s_errs.append(f"prompt {pid}: REQUIRED_MULTI task_count must be >= 2")
            elif cat in ("CAPABILITY_GAP", "CROSS_PROVIDER_EDGE") and tcnt < 1:
                s_errs.append(f"prompt {pid}: {cat} task_count must be >= 1")
        if not isinstance(rec.get("scenario_group"), str) or not SCENARIO_GROUP_RE.match(rec["scenario_group"]):
            s_errs.append(f"prompt {pid}: invalid scenario_group")
        if not isinstance(rec.get("author_id"), str) or not ACTOR_ID_RE.match(rec["author_id"]):
            s_errs.append(f"prompt {pid}: invalid author_id")
        if not isinstance(rec.get("prompt"), str) or not rec["prompt"].strip():
            s_errs.append(f"prompt {pid}: empty prompt text")
        p_by_id[pid] = rec

    l_by_id: dict[str, dict[str, Any]] = {}
    for rec in l_rows:
        pid = rec.get("id")
        if not isinstance(pid, str) or not PROMPT_ID_RE.match(pid):
            s_errs.append(f"invalid label id: {pid!r}")
            continue
        if pid in l_by_id:
            s_errs.append(f"duplicate label id: {pid}")
            continue
        missing = sorted(LABEL_REQUIRED_KEYS - set(rec.keys()))
        if missing:
            s_errs.append(f"label {pid} missing required keys: {missing}")
        req_skills = rec.get("required_skill_ids")
        acc_alts = rec.get("acceptable_alternatives")
        if not isinstance(req_skills, list) or len(req_skills) != len(set(req_skills)):
            s_errs.append(f"label {pid}: required_skill_ids must be unique list")
        else:
            for sid in req_skills:
                if sid not in canonical_skill_ids:
                    s_errs.append(f"label {pid}: non-canonical skill_id {sid!r}")
        if not isinstance(acc_alts, list) or len(acc_alts) != len(set(acc_alts)):
            s_errs.append(f"label {pid}: acceptable_alternatives must be unique list")
        else:
            for sid in acc_alts:
                if sid not in canonical_skill_ids:
                    s_errs.append(f"label {pid}: non-canonical alternative skill_id {sid!r}")
        if isinstance(req_skills, list) and isinstance(acc_alts, list) and (set(req_skills) & set(acc_alts)):
            s_errs.append(f"label {pid}: acceptable_alternatives must be disjoint from required_skill_ids")

        cat = rec.get("primary_partition")
        if cat in ("NEGATIVE_CONTROL", "CAPABILITY_GAP") and isinstance(req_skills, list) and len(req_skills) != 0:
            s_errs.append(f"label {pid}: {cat} must have empty required_skill_ids")
        elif cat == "REQUIRED_SINGLE" and isinstance(req_skills, list) and len(req_skills) != 1:
            s_errs.append(f"label {pid}: REQUIRED_SINGLE must have 1 required_skill_id")
        elif cat == "REQUIRED_MULTI" and isinstance(req_skills, list) and len(req_skills) < 2:
            s_errs.append(f"label {pid}: REQUIRED_MULTI must have >= 2 required_skill_ids")
        elif cat == "CROSS_PROVIDER_EDGE" and isinstance(req_skills, list) and len(req_skills) < 1:
            s_errs.append(f"label {pid}: CROSS_PROVIDER_EDGE must have >= 1 required_skill_id")

        _validate_single_annotator(rec.get("annotator_a"), "annotator_a", pid, canonical_skill_ids, s_errs)
        _validate_single_annotator(rec.get("annotator_b"), "annotator_b", pid, canonical_skill_ids, s_errs)

        status = rec.get("adjudication_status")
        if status not in VALID_ADJUDICATION_STATUS:
            s_errs.append(f"label {pid}: invalid adjudication_status {status!r}")
        else:
            aa = rec.get("annotator_a")
            bb = rec.get("annotator_b")
            agree = False
            if isinstance(aa, dict) and isinstance(bb, dict):
                agree = (
                    aa.get("primary_partition") == bb.get("primary_partition")
                    and aa.get("negative_subtype") == bb.get("negative_subtype")
                    and aa.get("task_count") == bb.get("task_count")
                    and sorted(aa.get("required_skill_ids", [])) == sorted(bb.get("required_skill_ids", []))
                )
            if status == "AGREE_UNANIMOUS" and not agree:
                s_errs.append(f"label {pid}: claims AGREE_UNANIMOUS despite annotator disagreement")
            if status == "ADJUDICATED":
                adj_id = rec.get("adjudicator_id")
                adj_rat = rec.get("adjudication_rationale")
                if not isinstance(adj_id, str) or not ACTOR_ID_RE.match(adj_id):
                    s_errs.append(f"label {pid}: ADJUDICATED requires valid adjudicator_id")
                if not isinstance(adj_rat, str) or len(adj_rat.strip()) < 8:
                    s_errs.append(f"label {pid}: ADJUDICATED requires detailed adjudication_rationale")
        if not isinstance(rec.get("ambiguity_flag"), bool):
            s_errs.append(f"label {pid}: ambiguity_flag must be boolean")
        l_by_id[pid] = rec

    if set(p_by_id.keys()) != set(l_by_id.keys()):
        s_errs.append("1:1 prompt-to-label bijection failed")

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
        pr, lb = p_by_id[pid], l_by_id[pid]
        for fld in ("dataset", "primary_partition", "negative_subtype", "task_count"):
            if pr.get(fld) != lb.get(fld):
                s_errs.append(f"cross-file mismatch [{pid}].{fld}")

        actors = [
            pr.get("author_id"),
            lb["annotator_a"].get("annotator_id") if isinstance(lb.get("annotator_a"), dict) else None,
            lb["annotator_b"].get("annotator_id") if isinstance(lb.get("annotator_b"), dict) else None,
            lb.get("adjudicator_id"),
        ]
        non_empty = [a for a in actors if isinstance(a, str) and a]
        if len(non_empty) != len(set(non_empty)):
            s_errs.append(f"role separation violated on {pid}: {non_empty}")

        cat = pr.get("primary_partition")
        sub = pr.get("negative_subtype")
        tcnt = pr.get("task_count", 0)
        if cat == "NEGATIVE_CONTROL" and sub == "ORDINARY":
            counts["negative_ordinary"] += 1
        elif cat == "NEGATIVE_CONTROL" and sub == "HARD_TECHNICAL":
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

    # Complete strata quota validation
    for fld, expected in (
        ("total", quotas.total),
        ("negative_ordinary", quotas.negative_ordinary),
        ("negative_hard_technical", quotas.negative_hard_technical),
        ("required_single", quotas.required_single),
        ("required_multi", quotas.required_multi),
        ("capability_gap", quotas.capability_gap),
        ("cross_provider_edge", quotas.cross_provider_edge),
    ):
        if counts[fld] != expected:
            s_errs.append(f"quota mismatch for {fld}: found {counts[fld]}, expected {expected}")
    if counts["required_multi_three_plus"] < quotas.required_multi_three_plus:
        s_errs.append(
            f"quota shortfall for REQUIRED_MULTI 3+-tasks: found {counts['required_multi_three_plus']}, expected >= {quotas.required_multi_three_plus}"
        )

    # Exact duplicate rejection & trigram >= 0.80 disposition verification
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
    for item in disp_list:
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
                    s_errs.append(f"unresolved near-duplicate {pkey[1]} vs {pkey[2]}")
                else:
                    if disp.get("prompt_a_sha256") != hashlib.sha256(t_first.encode("utf-8")).hexdigest():
                        s_errs.append(f"stale disposition prompt_a_sha256 for {pkey[1]} vs {pkey[2]}")
                    if disp.get("prompt_b_sha256") != hashlib.sha256(t_sec.encode("utf-8")).hexdigest():
                        s_errs.append(f"stale disposition prompt_b_sha256 for {pkey[1]} vs {pkey[2]}")
                    decl = float(disp.get("measured_trigram_jaccard", -1.0))
                    if not math.isfinite(decl) or abs(round(decl, 6) - round(sim, 6)) > 1e-6:
                        s_errs.append(f"disposition similarity mismatch for {pkey[1]} vs {pkey[2]}")

    if i_errs or s_errs:
        return None, i_errs, s_errs

    frozen_prompts = tuple(
        FrozenPromptRecord(
            prompt_id=pid,
            dataset=str(pr["dataset"]),
            primary_partition=str(pr["primary_partition"]),
            negative_subtype=str(pr["negative_subtype"]),
            task_count=int(pr["task_count"]),
            scenario_group=str(pr["scenario_group"]),
            author_id=str(pr["author_id"]),
            prompt_text=str(pr["prompt"]),
        )
        for pid, pr in sorted(p_by_id.items())
    )
    frozen_labels = MappingProxyType({
        pid: FrozenLabelRecord(
            prompt_id=pid,
            dataset=str(lb["dataset"]),
            primary_partition=str(lb["primary_partition"]),
            negative_subtype=str(lb["negative_subtype"]),
            task_count=int(lb["task_count"]),
            required_skill_ids=tuple(lb["required_skill_ids"]),
            acceptable_alternatives=tuple(lb["acceptable_alternatives"]),
            adjudication_status=str(lb["adjudication_status"]),
            ambiguity_flag=bool(lb["ambiguity_flag"]),
        )
        for pid, lb in sorted(l_by_id.items())
    })
    snap = ExecutableDatasetSnapshot(
        prompts_sha256=p_sha,
        labels_sha256=l_sha,
        dispositions_sha256=d_sha,
        manifest_sha256=m_sha,
        protocol_sha256=str(man["protocol_sha256"]),
        catalog_sha256=str(man["canonical_catalog_sha256"]),
        prompts=frozen_prompts,
        labels_by_id=frozen_labels,
        counts=MappingProxyType(counts),
    )
    return snap, i_errs, s_errs


class SQLitePermissionLedger:
    """PREF-04: Transactional SQLite single-use permission store using BEGIN EXCLUSIVE."""

    def __init__(self, db_path: str) -> None:
        self.db_path = check_safe_path(db_path, "permission_ledger_db", block_restricted=True)
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path, timeout=30.0, isolation_level=None)
        try:
            conn.execute("PRAGMA synchronous=FULL")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS consumed_permissions (
                    permission_id TEXT PRIMARY KEY,
                    eval_config_id TEXT NOT NULL,
                    manifest_sha256 TEXT NOT NULL,
                    consumed_utc TEXT NOT NULL
                )
                """
            )
        finally:
            conn.close()

    def try_consume_once(self, permission_id: str, eval_config_id: str, manifest_sha256: str) -> tuple[bool, str | None]:
        conn = sqlite3.connect(self.db_path, timeout=30.0, isolation_level=None)
        try:
            conn.execute("BEGIN EXCLUSIVE")
            try:
                conn.execute(
                    """
                    INSERT INTO consumed_permissions (permission_id, eval_config_id, manifest_sha256, consumed_utc)
                    VALUES (?, ?, ?, ?)
                    """,
                    (permission_id, eval_config_id, manifest_sha256, datetime.now(timezone.utc).isoformat()),
                )
                conn.execute("COMMIT")
                return True, None
            except sqlite3.IntegrityError:
                conn.execute("ROLLBACK")
                return False, f"PREF-04: single-use permission_id {permission_id!r} already consumed (replay blocked)"
            except Exception:
                conn.execute("ROLLBACK")
                raise
        finally:
            conn.close()


def _verify_trusted_record(
    *,
    path_str: str,
    candidate_dir_real: str,
    expected_sha256: str,
    hmac_key: bytes,
    allow_synthetic_unit_test_domain: bool,
    label: str,
) -> tuple[dict[str, Any], list[str], bool]:
    errs: list[str] = []
    rp, raw, got_sha = read_once_bytes_sha256(path_str, label, block_restricted=True)
    assert_outside_candidate(rp, candidate_dir_real, label)
    if not HEX64_RE.match(expected_sha256) or got_sha != expected_sha256:
        errs.append(f"{label}: SHA-256 pin mismatch")
    try:
        rec = strict_json_loads(raw.decode("utf-8"))
        if not isinstance(rec, dict):
            return {}, errs + [f"{label}: must be JSON object"], True
    except Exception as exc:
        return {}, errs + [f"{label}: parse failure ({exc})"], True

    tag = rec.get("hmac_sha256")
    if not isinstance(tag, str) or not HEX64_RE.match(tag):
        errs.append(f"{label}: missing valid hmac_sha256")
    elif not hmac.compare_digest(tag, compute_canonical_hmac(rec, hmac_key)):
        errs.append(f"{label}: HMAC-SHA256 verification failed")

    tdom = str(rec.get("trust_domain", ""))
    if tdom == "PRODUCTION_HUMAN_TRUST_ANCHOR" and rec.get("synthetic_test_only") is not True:
        is_synth = False
    elif allow_synthetic_unit_test_domain and tdom == "SYNTHETIC_UNIT_TEST_ONLY":
        is_synth = True
    else:
        errs.append(f"{label}: untrusted trust_domain={tdom!r}")
        is_synth = True
    return rec, errs, is_synth


def run_governed_evaluation(
    *,
    candidate_dir: str,
    prompts_path: str,
    labels_path: str,
    dispositions_path: str,
    manifest_path: str,
    governance_bundle_path: str,
    pinned_governance_bundle_sha256: str,
    hmac_key: bytes,
    seal_attestation_path: str,
    screening_receipt_path: str | None = None,
    eval_permission_path: str | None = None,
    eval_config_file_path: str | None = None,
    permission_ledger_db_path: str | None = None,
    consume_and_execute: bool = False,
    runner_fn: Callable[[ExecutableDatasetSnapshot], dict[str, Any]] | None = None,
    quotas: QuotaSpec | None = None,
    allow_synthetic_unit_test_domain: bool = False,
    legacy_validator_output: dict[str, Any] | None = None,
    caller_override_authorized: bool = False,
) -> dict[str, Any]:
    """Fail-closed governed evaluation launcher enforcing PREF-01 through PREF-05."""
    # PREF-01: Legacy validator flags and caller overrides NEVER bypass preflight
    _ = (legacy_validator_output, caller_override_authorized)
    if not isinstance(hmac_key, (bytes, bytearray)) or len(hmac_key) < 16:
        raise ValueError("PREF-01: valid external hmac_key (>=16 bytes) required")

    cand_real = check_safe_path(candidate_dir, "candidate_dir", block_restricted=True)

    # Verify externally pinned governance bundle
    gov, gov_errs, gov_is_synth = _verify_trusted_record(
        path_str=governance_bundle_path,
        candidate_dir_real=cand_real,
        expected_sha256=pinned_governance_bundle_sha256,
        hmac_key=bytes(hmac_key),
        allow_synthetic_unit_test_domain=allow_synthetic_unit_test_domain,
        label="governance_bundle",
    )
    if gov_errs:
        raise PermissionError(f"PREF-01 governance verification failed: {gov_errs}")

    # Enforce strict production quotas unless explicitly in synthetic unit-test domain
    effective_quotas = PRODUCTION_QUOTAS
    if quotas is not None:
        if not (allow_synthetic_unit_test_domain and gov_is_synth):
            raise PermissionError("PREF-02: non-production QuotaSpec forbidden outside synthetic unit tests")
        effective_quotas = quotas

    req_hist = gov.get("required_historical_files")
    if not isinstance(req_hist, dict) or not req_hist:
        raise ValueError("PREF-05: governance must declare non-empty required_historical_files")
    for fn, fh in req_hist.items():
        if not isinstance(fn, str) or not isinstance(fh, str) or not HEX64_RE.match(fh):
            raise ValueError(f"PREF-05: invalid required_historical_files entry {fn!r}")

    pinned_proto_sha = str(gov.get("pinned_protocol_sha256", ""))
    pinned_cat_sha = str(gov.get("pinned_catalog_sha256", ""))
    pinned_eval_cfg_id = str(gov.get("pinned_eval_config_id", ""))
    pinned_eval_cfg_sha = str(gov.get("pinned_eval_config_sha256", ""))
    pinned_seal_sha = str(gov.get("pinned_seal_attestation_sha256", ""))
    if not all(HEX64_RE.match(x) for x in (pinned_proto_sha, pinned_cat_sha, pinned_eval_cfg_sha, pinned_seal_sha)):
        raise ValueError("PREF-01: governance bundle missing valid 64-hex pins")
    if not pinned_eval_cfg_id:
        raise ValueError("PREF-01: governance bundle missing pinned_eval_config_id")

    canonical_skills = frozenset(gov.get("canonical_skill_ids", []))
    if not canonical_skills:
        raise ValueError("PREF-02: governance bundle missing canonical_skill_ids")

    # PREF-02 & PREF-03: Single-read validate -> immutable snapshot
    snapshot, i_errs, s_errs = _load_and_validate_snapshot(
        candidate_dir_real=cand_real,
        prompts_path=prompts_path,
        labels_path=labels_path,
        dispositions_path=dispositions_path,
        manifest_path=manifest_path,
        pinned_protocol_sha256=pinned_proto_sha,
        pinned_catalog_sha256=pinned_cat_sha,
        canonical_skill_ids=canonical_skills,
        quotas=effective_quotas,
    )
    seal_errors = list(i_errs) + list(s_errs)

    # Verify Reusable Seal Attestation
    seal_rec, seal_trust_errs, seal_is_synth = _verify_trusted_record(
        path_str=seal_attestation_path,
        candidate_dir_real=cand_real,
        expected_sha256=pinned_seal_sha,
        hmac_key=bytes(hmac_key),
        allow_synthetic_unit_test_domain=allow_synthetic_unit_test_domain,
        label="seal_attestation",
    )
    seal_errors.extend(seal_trust_errs)

    if seal_rec and snapshot is not None:
        if seal_rec.get("receipt_type") != "TRACK_B_DEV_V1_REUSABLE_SEAL_ATTESTATION":
            seal_errors.append("seal_attestation: invalid receipt_type")
        if seal_rec.get("approved") is not True:
            seal_errors.append("seal_attestation: approved != True")
        if not ACTOR_ID_RE.match(str(seal_rec.get("approver_id", ""))):
            seal_errors.append("seal_attestation: invalid approver_id")
        bnd = seal_rec.get("bound_snapshot", {})
        for k, v in (
            ("prompts_sha256", snapshot.prompts_sha256),
            ("labels_sha256", snapshot.labels_sha256),
            ("dispositions_sha256", snapshot.dispositions_sha256),
            ("manifest_sha256", snapshot.manifest_sha256),
            ("protocol_sha256", pinned_proto_sha),
            ("catalog_sha256", pinned_cat_sha),
        ):
            if bnd.get(k) != v:
                seal_errors.append(f"seal_attestation bound_snapshot.{k} mismatch")

        # PREF-05: Authenticated Screening Evidence OR explicit external human waiver
        waiver = seal_rec.get("historical_screening_waiver")
        if isinstance(waiver, dict) and waiver.get("waived") is True:
            if not ACTOR_ID_RE.match(str(waiver.get("waiver_approver_id", ""))):
                seal_errors.append("seal_attestation waiver invalid waiver_approver_id")
            if len(str(waiver.get("waiver_reason", "")).strip()) < 10:
                seal_errors.append("seal_attestation waiver requires rationale")
            scr_is_synth = seal_is_synth
        else:
            pinned_scr_sha = str(gov.get("pinned_screening_receipt_sha256", ""))
            if not screening_receipt_path or not HEX64_RE.match(pinned_scr_sha):
                seal_errors.append("PREF-05: authenticated screening_receipt_path and pinned_screening_receipt_sha256 required")
                scr_is_synth = True
            else:
                scr_rec, scr_errs, scr_is_synth = _verify_trusted_record(
                    path_str=screening_receipt_path,
                    candidate_dir_real=cand_real,
                    expected_sha256=pinned_scr_sha,
                    hmac_key=bytes(hmac_key),
                    allow_synthetic_unit_test_domain=allow_synthetic_unit_test_domain,
                    label="screening_receipt",
                )
                seal_errors.extend(scr_errs)
                if scr_rec:
                    if scr_rec.get("receipt_type") != "TRACK_B_DEV_V1_HISTORICAL_SCREENING_EVIDENCE":
                        seal_errors.append("PREF-05: invalid screening receipt_type")
                    if scr_rec.get("prompts_sha256") != snapshot.prompts_sha256:
                        seal_errors.append("PREF-05: screening receipt prompts_sha256 mismatch")
                    if scr_rec.get("dispositions_sha256") != snapshot.dispositions_sha256:
                        seal_errors.append("PREF-05: screening receipt dispositions_sha256 mismatch")
                    if scr_rec.get("screened_historical_hashes") != req_hist:
                        seal_errors.append("PREF-05: incomplete or mismatched historical reference hashes")
    else:
        scr_is_synth = True

    seal_verified = (len(seal_errors) == 0 and snapshot is not None)

    # Separated Single-Use Execution Permission & Runner Dispatch
    eval_errors: list[str] = []
    eval_verified = False
    eval_is_synth = True
    consumed_perm_id: str | None = None
    execution_result: dict[str, Any] | None = None

    if seal_verified and eval_permission_path is not None:
        pinned_ev_sha = str(gov.get("pinned_eval_permission_sha256", ""))
        assert snapshot is not None
        ev_rec, ev_errs, eval_is_synth = _verify_trusted_record(
            path_str=eval_permission_path,
            candidate_dir_real=cand_real,
            expected_sha256=pinned_ev_sha,
            hmac_key=bytes(hmac_key),
            allow_synthetic_unit_test_domain=allow_synthetic_unit_test_domain,
            label="eval_permission",
        )
        eval_errors.extend(ev_errs)
        if ev_rec:
            if ev_rec.get("receipt_type") != "TRACK_B_DEV_V1_SINGLE_USE_EXECUTION_PERMISSION":
                eval_errors.append("eval_permission: invalid receipt_type")
            if ev_rec.get("approved") is not True:
                eval_errors.append("eval_permission: approved != True")
            perm_id = ev_rec.get("permission_id")
            if not isinstance(perm_id, str) or len(perm_id.strip()) < 8:
                eval_errors.append("eval_permission: invalid permission_id")
            else:
                consumed_perm_id = perm_id

            if ev_rec.get("sealed_manifest_sha256") != snapshot.manifest_sha256:
                eval_errors.append("eval_permission: sealed_manifest_sha256 mismatch")
            if ev_rec.get("prompts_sha256") != snapshot.prompts_sha256 or ev_rec.get("labels_sha256") != snapshot.labels_sha256:
                eval_errors.append("eval_permission: prompts/labels hash mismatch")
            if ev_rec.get("approved_eval_config_id") != pinned_eval_cfg_id:
                eval_errors.append("eval_permission: approved_eval_config_id mismatch")
            if ev_rec.get("approved_eval_config_sha256") != pinned_eval_cfg_sha:
                eval_errors.append("eval_permission: approved_eval_config_sha256 mismatch")

            if not eval_config_file_path:
                eval_errors.append("eval_config_file_path required")
            else:
                _, _, got_cfg_sha = read_once_bytes_sha256(eval_config_file_path, "eval_config_file", block_restricted=True)
                if got_cfg_sha != pinned_eval_cfg_sha:
                    eval_errors.append("eval_config_file SHA-256 mismatch against governance pin")

            if not permission_ledger_db_path:
                eval_errors.append("PREF-04: permission_ledger_db_path required")
            else:
                assert_outside_candidate(
                    check_safe_path(permission_ledger_db_path, "permission_ledger_db"),
                    cand_real,
                    "permission_ledger_db",
                )

            if not eval_errors and consume_and_execute and consumed_perm_id and permission_ledger_db_path:
                ledger = SQLitePermissionLedger(permission_ledger_db_path)
                ok_consume, c_err = ledger.try_consume_once(consumed_perm_id, pinned_eval_cfg_id, snapshot.manifest_sha256)
                if not ok_consume:
                    eval_errors.append(c_err or "permission consumption rejected")
                else:
                    eval_verified = True
                    if runner_fn is not None:
                        execution_result = runner_fn(snapshot)
            elif not eval_errors:
                eval_verified = True

    any_synth = gov_is_synth or seal_is_synth or scr_is_synth or eval_is_synth
    return {
        "structure_valid": snapshot is not None,
        "integrity_verified": len(i_errs) == 0,
        "seal_verified": seal_verified,
        "evaluation_authorized": bool(eval_verified and not any_synth),
        "synthetic_preflight_verified": bool(eval_verified and any_synth),
        "permission_consumed": bool(consume_and_execute and eval_verified),
        "execution_result": execution_result,
        "seal_errors": seal_errors,
        "evaluation_errors": eval_errors,
    }
