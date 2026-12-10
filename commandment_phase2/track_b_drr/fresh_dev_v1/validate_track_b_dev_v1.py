#!/usr/bin/env python3
"""
validate_track_b_dev_v1.py
Standard-library-only dataset validator for TRACK_B_DEV_V1.

Enforces:
- Prompt and label JSONL schema compliance (strict keys, types, regexes).
- 1:1 prompt-label bijection and partition/subtype/task_count consistency.
- Canonical 95 skill ID validation against pinned skill_metadata_router_v4.json.
- Diagnostic-only acceptable_alternatives disjointness from required_skill_ids.
- Blind dual-annotator and adjudicated/unanimous status enforcement.
- Intra-dataset exact normalized duplicate rejection and trigram Jaccard >= 0.80 flagging.
- Strict N=400 quota validation (60 ord neg, 60 hard neg, 100 single, 100 multi w/ >=40 3+, 50 gap, 30 cross).
- Strict historical-dev allowlist enforcement for optional overlap screening (zero restricted access).
- Empty template & dataset manifest verification.
"""

import argparse
import hashlib
import json
import os
import re
import sys

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
DRR_DIR = os.path.abspath(os.path.join(THIS_DIR, ".."))
PHASE2_DIR = os.path.abspath(os.path.join(DRR_DIR, ".."))
ARCH_DIR = os.path.join(PHASE2_DIR, "architecture_investigation")

DEFAULT_CATALOG_PATH = os.path.join(ARCH_DIR, "indexes", "skill_metadata_router_v4.json")
PINNED_CATALOG_SHA256 = "6204ea03008ba2eafeb6cac2d321c4dfe07a75e7e3e459e4df74b8c9fcc3fa4e"

ALLOWED_HISTORICAL_PROMPT_FILES = {
    "phase2_tuning_prompts_frozen_v1.jsonl": "1a8f8239c18d8e7a2c4fda7871e3260ba685865e5eb6ba78f037121441b62a70",
    "development_diagnostic_prompts_v1.jsonl": "4e48b02b4aa985c4d76c57eb4531bf6749d1750b335087b6f97df9a22169f530",
    "development_diagnostic_prompts_v2.jsonl": "155b57baef408a20344b5d5d6eed547bddf338f11c62dffd5a79c3ce0f472b12",
    "development_validation_prompts_v1.jsonl": "91cbe0d4d32a56aba3bc137a335f02d55dd6c7352d80c4820875cde8754b6481",
}

ID_RE = re.compile(r"^TBDEV1-(NEG-ORD|NEG-HARD|SGL|MLT|GAP|XPR)-[0-9]{3}$")
SCENARIO_GROUP_RE = re.compile(r"^[a-z0-9][a-z0-9_]{2,63}$")

VALID_PARTITIONS = {
    "NEGATIVE_CONTROL",
    "REQUIRED_SINGLE",
    "REQUIRED_MULTI",
    "CAPABILITY_GAP",
    "CROSS_PROVIDER_EDGE",
}
VALID_NEG_SUBTYPES = {"ORDINARY", "HARD_TECHNICAL", "NONE"}
VALID_ADJUDICATOR_STATUS = {"AGREE_UNANIMOUS", "ADJUDICATED"}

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
LABEL_OPTIONAL_KEYS = {"adjudicator_id"}


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_canonical_skills(catalog_path: str = DEFAULT_CATALOG_PATH, verify_hash: bool = True) -> frozenset[str]:
    if verify_hash:
        got = file_sha256(catalog_path)
        if got != PINNED_CATALOG_SHA256:
            raise ValueError(f"Canonical catalog hash mismatch: {got} != {PINNED_CATALOG_SHA256}")
    with open(catalog_path, "r", encoding="utf-8") as f:
        skills = json.load(f)["skills"]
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
            try:
                obj = json.loads(s)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{idx}: invalid JSON: {exc}") from exc
            if not isinstance(obj, dict):
                raise ValueError(f"{path}:{idx}: record must be JSON object")
            rows.append(obj)
    return rows


def validate_prompt_record(rec: dict, line_no: int) -> list[str]:
    errs = []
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
    if isinstance(rec["task_count"], bool) or not isinstance(rec["task_count"], int) or rec["task_count"] < 0:
        errs.append(f"prompt[{pid}]: invalid task_count {rec['task_count']!r}")
    if not isinstance(rec["scenario_group"], str) or not SCENARIO_GROUP_RE.match(rec["scenario_group"]):
        errs.append(f"prompt[{pid}]: invalid scenario_group {rec['scenario_group']!r}")
    for field, min_len in (("author_id", 3), ("source_provenance", 5), ("author_rationale", 5), ("prompt", 5)):
        if not isinstance(rec[field], str) or len(rec[field].strip()) < min_len:
            errs.append(f"prompt[{pid}]: invalid/short {field}")
    return errs


def validate_label_record(rec: dict, line_no: int, canonical_skills: frozenset[str]) -> list[str]:
    errs = []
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
    cat = rec["primary_partition"]
    sub = rec["negative_subtype"]
    tcnt = rec["task_count"]
    if cat not in VALID_PARTITIONS:
        errs.append(f"label[{pid}]: invalid primary_partition {cat!r}")
    if sub not in VALID_NEG_SUBTYPES:
        errs.append(f"label[{pid}]: invalid negative_subtype {sub!r}")
    if isinstance(tcnt, bool) or not isinstance(tcnt, int) or tcnt < 0:
        errs.append(f"label[{pid}]: invalid task_count {tcnt!r}")

    req = rec["required_skill_ids"]
    alt = rec["acceptable_alternatives"]
    if not isinstance(req, list) or len(req) != len(set(req)):
        errs.append(f"label[{pid}]: required_skill_ids must be a list of unique strings")
        req = []
    if not isinstance(alt, list) or len(alt) != len(set(alt)):
        errs.append(f"label[{pid}]: acceptable_alternatives must be a list of unique strings")
        alt = []

    for s in req:
        if s not in canonical_skills:
            errs.append(f"label[{pid}]: unknown canonical skill ID in required_skill_ids: {s!r}")
    for s in alt:
        if s not in canonical_skills:
            errs.append(f"label[{pid}]: unknown canonical skill ID in acceptable_alternatives: {s!r}")
    if set(req) & set(alt):
        errs.append(f"label[{pid}]: required_skill_ids and acceptable_alternatives must be disjoint")

    # Partition rules
    if cat == "NEGATIVE_CONTROL":
        if sub not in {"ORDINARY", "HARD_TECHNICAL"}:
            errs.append(f"label[{pid}]: NEGATIVE_CONTROL requires ORDINARY or HARD_TECHNICAL subtype")
        if req:
            errs.append(f"label[{pid}]: NEGATIVE_CONTROL must have empty required_skill_ids")
    else:
        if sub != "NONE":
            errs.append(f"label[{pid}]: non-negative partition must use negative_subtype='NONE'")
    if cat == "REQUIRED_SINGLE":
        if len(req) != 1 or tcnt != 1:
            errs.append(f"label[{pid}]: REQUIRED_SINGLE requires 1 skill and task_count=1")
    elif cat == "REQUIRED_MULTI":
        if len(req) < 2 or tcnt < 2:
            errs.append(f"label[{pid}]: REQUIRED_MULTI requires >=2 skills and task_count>=2")
    elif cat == "CAPABILITY_GAP":
        if req:
            errs.append(f"label[{pid}]: CAPABILITY_GAP must have empty required_skill_ids")
    elif cat == "CROSS_PROVIDER_EDGE":
        if len(req) < 1:
            errs.append(f"label[{pid}]: CROSS_PROVIDER_EDGE requires >=1 canonical skill ID")

    # Annotators & Adjudicator
    for ann_k in ("annotator_a", "annotator_b"):
        ann = rec[ann_k]
        if not isinstance(ann, dict) or not {"annotator_id", "primary_partition", "required_skill_ids", "ambiguity_flag"}.issubset(ann.keys()):
            errs.append(f"label[{pid}]: malformed {ann_k}")
        else:
            for s in ann["required_skill_ids"]:
                if s not in canonical_skills:
                    errs.append(f"label[{pid}]: unknown skill {s!r} in {ann_k}")
    if rec["annotator_a"].get("annotator_id") == rec["annotator_b"].get("annotator_id"):
        errs.append(f"label[{pid}]: annotator_a and annotator_b must be distinct individuals")
    if rec["adjudicator_status"] not in VALID_ADJUDICATOR_STATUS:
        errs.append(f"label[{pid}]: adjudicator_status must be AGREE_UNANIMOUS or ADJUDICATED")
    if not isinstance(rec["ambiguity_flag"], bool):
        errs.append(f"label[{pid}]: ambiguity_flag must be boolean")
    if not isinstance(rec["rationale"], str) or len(rec["rationale"].strip()) < 5:
        errs.append(f"label[{pid}]: rationale too short")
    return errs


def verify_allowlisted_historical_paths(paths: list[str]) -> list[str]:
    """Strictly allowlist ONLY the 4 authorized historical development prompt JSONLs."""
    verified = []
    for p in paths:
        norm_low = p.replace("\\", "/").lower()
        if any(bad in norm_low for bad in ("confirmation", "dev_ext", "dev-ext", "writex", "blind")):
            raise PermissionError(f"Quarantine violation: forbidden restricted dataset path {p!r}")
        bname = os.path.basename(p)
        if bname not in ALLOWED_HISTORICAL_PROMPT_FILES:
            raise PermissionError(f"Path {p!r} is not in ALLOWED_HISTORICAL_PROMPT_FILES allowlist")
        if not os.path.isfile(p):
            raise FileNotFoundError(f"Missing allowlisted historical file: {p}")
        got_sha = file_sha256(p)
        exp_sha = ALLOWED_HISTORICAL_PROMPT_FILES[bname]
        if got_sha != exp_sha:
            raise ValueError(f"Allowlisted file {bname} SHA mismatch: {got_sha} != {exp_sha}")
        verified.append(p)
    return verified


def validate_dataset(
    prompts_path: str,
    labels_path: str,
    *,
    manifest_path: str | None = None,
    catalog_path: str = DEFAULT_CATALOG_PATH,
    verify_catalog_hash: bool = True,
    allow_partial: bool = False,
    check_empty_template: bool = False,
    historical_prompt_paths: list[str] | None = None,
    trigram_threshold: float = 0.80,
) -> dict:
    canonical_skills = load_canonical_skills(catalog_path, verify_hash=verify_catalog_hash)
    prompts = _read_jsonl(prompts_path)
    labels = _read_jsonl(labels_path)

    errors: list[str] = []
    warnings: list[str] = []

    if check_empty_template:
        if prompts or labels:
            errors.append(f"Empty template check failed: found {len(prompts)} prompts and {len(labels)} labels")
        if manifest_path:
            with open(manifest_path, "r", encoding="utf-8") as mf:
                man = json.load(mf)
            if man.get("status") != "TEMPLATE_UNSEALED":
                errors.append(f"Template manifest status must be TEMPLATE_UNSEALED, got {man.get('status')!r}")
            if man.get("prompts_file", {}).get("record_count") != 0 or man.get("labels_file", {}).get("record_count") != 0:
                errors.append("Template manifest record_count must be 0")
            qatt = man.get("quarantine_attestation", {})
            if qatt.get("dev_extension_v1_accessed") is not False or qatt.get("confirmation_suites_accessed") is not False:
                errors.append("Quarantine attestation violated in template manifest")
        return {
            "valid": len(errors) == 0,
            "mode": "EMPTY_TEMPLATE",
            "errors": errors,
            "warnings": warnings,
            "counts": {"prompts": len(prompts), "labels": len(labels)},
        }

    p_by_id: dict[str, dict] = {}
    l_by_id: dict[str, dict] = {}
    for i, rec in enumerate(prompts, 1):
        errors.extend(validate_prompt_record(rec, i))
        pid = rec.get("id")
        if isinstance(pid, str):
            if pid in p_by_id:
                errors.append(f"Duplicate prompt id: {pid}")
            p_by_id[pid] = rec

    for i, rec in enumerate(labels, 1):
        errors.extend(validate_label_record(rec, i, canonical_skills))
        pid = rec.get("id")
        if isinstance(pid, str):
            if pid in l_by_id:
                errors.append(f"Duplicate label id: {pid}")
            l_by_id[pid] = rec

    if set(p_by_id.keys()) != set(l_by_id.keys()):
        errors.append(
            f"Prompt/label ID mismatch: only_in_prompts={sorted(set(p_by_id) - set(l_by_id))[:5]} "
            f"only_in_labels={sorted(set(l_by_id) - set(p_by_id))[:5]}"
        )

    for pid in sorted(set(p_by_id) & set(l_by_id)):
        p_rec = p_by_id[pid]
        l_rec = l_by_id[pid]
        for field in ("primary_partition", "negative_subtype", "task_count"):
            if p_rec.get(field) != l_rec.get(field):
                errors.append(f"Cross-file {field} mismatch on {pid}: {p_rec.get(field)!r} vs {l_rec.get(field)!r}")

    # Exact normalized duplicate & trigram Jaccard >= 0.80 detection
    exact_seen: dict[str, str] = {}
    trigram_cache: list[tuple[str, set[str]]] = []
    flagged_near_dups: list[dict] = []

    for rec in prompts:
        pid = str(rec.get("id", ""))
        txt = rec.get("prompt", "")
        if not isinstance(txt, str):
            continue
        nx = normalize_text_exact(txt)
        if nx in exact_seen:
            errors.append(f"Exact normalized duplicate prompt text between {exact_seen[nx]} and {pid}")
        else:
            exact_seen[nx] = pid

        tg = char_trigrams(txt)
        for prev_id, prev_tg in trigram_cache:
            j = trigram_jaccard(tg, prev_tg)
            if j >= trigram_threshold:
                flagged_near_dups.append({"id_a": prev_id, "id_b": pid, "trigram_jaccard": round(j, 4)})
                warnings.append(f"Near-duplicate review flag J3={j:.4f} >= {trigram_threshold}: {prev_id} vs {pid}")
        trigram_cache.append((pid, tg))

    # Optional allowlisted historical dev overlap check
    historical_flags: list[dict] = []
    if historical_prompt_paths:
        safe_paths = verify_allowlisted_historical_paths(historical_prompt_paths)
        hist_exact: dict[str, str] = {}
        hist_tgs: list[tuple[str, set[str]]] = []
        for hp in safe_paths:
            for hr in _read_jsonl(hp):
                hid = hr["id"]
                htxt = hr["prompt"]
                hnx = normalize_text_exact(htxt)
                hist_exact[hnx] = hid
                hist_tgs.append((hid, char_trigrams(htxt)))
        for rec in prompts:
            pid = str(rec.get("id", ""))
            txt = rec.get("prompt", "")
            nx = normalize_text_exact(txt)
            if nx in hist_exact:
                errors.append(f"Exact overlap with historical dev prompt {hist_exact[nx]}: {pid}")
            tg = char_trigrams(txt)
            for hid, htg in hist_tgs:
                j = trigram_jaccard(tg, htg)
                if j >= trigram_threshold:
                    historical_flags.append({"fresh_id": pid, "historical_id": hid, "trigram_jaccard": round(j, 4)})
                    warnings.append(f"Historical dev similarity flag J3={j:.4f} >= {trigram_threshold}: {pid} vs {hid}")

    # Stratum counts
    counts = {
        "total": len(prompts),
        "negative_ordinary": sum(1 for r in prompts if r.get("primary_partition") == "NEGATIVE_CONTROL" and r.get("negative_subtype") == "ORDINARY"),
        "negative_hard_technical": sum(1 for r in prompts if r.get("primary_partition") == "NEGATIVE_CONTROL" and r.get("negative_subtype") == "HARD_TECHNICAL"),
        "required_single": sum(1 for r in prompts if r.get("primary_partition") == "REQUIRED_SINGLE"),
        "required_multi": sum(1 for r in prompts if r.get("primary_partition") == "REQUIRED_MULTI"),
        "required_multi_three_plus": sum(1 for r in prompts if r.get("primary_partition") == "REQUIRED_MULTI" and isinstance(r.get("task_count"), int) and r.get("task_count", 0) >= 3),
        "capability_gap": sum(1 for r in prompts if r.get("primary_partition") == "CAPABILITY_GAP"),
        "cross_provider_edge": sum(1 for r in prompts if r.get("primary_partition") == "CROSS_PROVIDER_EDGE"),
    }

    if not allow_partial:
        expected = {
            "total": 400,
            "negative_ordinary": 60,
            "negative_hard_technical": 60,
            "required_single": 100,
            "required_multi": 100,
            "capability_gap": 50,
            "cross_provider_edge": 30,
        }
        for k, exp_v in expected.items():
            if counts[k] != exp_v:
                errors.append(f"Quota mismatch for {k}: got {counts[k]}, expected {exp_v}")
        if counts["required_multi_three_plus"] < 40:
            errors.append(
                f"Insufficient 3+-task REQUIRED_MULTI prompts: got {counts['required_multi_three_plus']}, minimum 40"
            )

    if manifest_path:
        with open(manifest_path, "r", encoding="utf-8") as mf:
            man = json.load(mf)
        if man.get("dataset_name") != "TRACK_B_DEV_V1":
            errors.append("Manifest dataset_name mismatch")
        if man.get("canonical_catalog_sha256") != PINNED_CATALOG_SHA256:
            errors.append("Manifest canonical_catalog_sha256 mismatch")
        qatt = man.get("quarantine_attestation", {})
        if qatt.get("dev_extension_v1_accessed") is not False or qatt.get("confirmation_suites_accessed") is not False:
            errors.append("Manifest quarantine_attestation failed")
        if not allow_partial and man.get("status") != "SEALED_FOR_AUTHORIZED_EVALUATION":
            errors.append(f"Full dataset manifest status must be SEALED_FOR_AUTHORIZED_EVALUATION, got {man.get('status')!r}")

    return {
        "valid": len(errors) == 0,
        "mode": "PARTIAL" if allow_partial else "STRICT_FULL_400",
        "errors": errors,
        "warnings": warnings,
        "flagged_near_duplicates": flagged_near_dups,
        "flagged_historical_overlaps": historical_flags,
        "counts": counts,
    }


def main():
    ap = argparse.ArgumentParser(description="Validate TRACK_B_DEV_V1 prompts, labels, templates, and manifest.")
    ap.add_argument("--prompts", required=True)
    ap.add_argument("--labels", required=True)
    ap.add_argument("--manifest", default=None)
    ap.add_argument("--allow-partial", action="store_true")
    ap.add_argument("--check-empty-template", action="store_true")
    ap.add_argument("--check-historical-overlap", nargs="*", default=None)
    args = ap.parse_args()

    report = validate_dataset(
        args.prompts,
        args.labels,
        manifest_path=args.manifest,
        allow_partial=args.allow_partial,
        check_empty_template=args.check_empty_template,
        historical_prompt_paths=args.check_historical_overlap,
    )
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["valid"] else 1)


if __name__ == "__main__":
    main()
