#!/usr/bin/env python3
"""
score_router_v5.py
Canonical evaluation scorer and preregistered selection engine for
The Commandment Router v5 (AMD-D8-A, AMD-D8-C Revision 2).
Does not access quarantined or blind datasets directly.
"""

from typing import Any


REQUIRED_CATEGORIES = {"REQUIRED_SINGLE", "REQUIRED_MULTI"}
VALID_CATEGORIES = REQUIRED_CATEGORIES | {"NEGATIVE_CONTROL", "CAPABILITY_GAP", "CROSS_PROVIDER_EDGE"}


def compute_activation(gate_active: bool, top8: list[str]) -> tuple[bool, bool]:
    """
    AMD-D8-A / Protocol v5 Amendment 1 contract:
      activation(p) = gate_active(p) OR len(top8(p)) > 0
      hard_invariant_violation = (not gate_active(p)) AND len(top8(p)) > 0
    """
    has_output = len(top8) > 0
    return bool(gate_active or has_output), (not gate_active) and has_output


def score_predictions(records: list[dict[str, Any]], gsd_skills: set[str] | None = None, gcp_skills: set[str] | None = None) -> dict[str, Any]:
    """
    Evaluate list of prediction records:
      record = {
        "prompt_id": str,
        "category": one of VALID_CATEGORIES,
        "required_skills": list[str],
        "output": {"decision": str, "top8": list[str], "effective_score": float, "gate_active": bool, "reason": str},
        "diagnostics": optional dict from route_with_diagnostics()
      }
    """
    gsd_skills = gsd_skills or set()
    gcp_skills = gcp_skills or set()

    req_recalls = []
    single_recalls = []
    multi_recalls = []
    cmsr_hits = []
    coverage_hits = []
    req_precisions = []
    gsd_recalls = []
    non_gsd_recalls = []

    neg_total = 0
    neg_activations = 0
    gap_total = 0
    gap_injections = 0
    cp_recalls = []
    cp_gcp_bleed = 0

    hard_violations = []
    gate_open_empty_shortlist = []
    boundary_misses = []

    stage_sums = {
        "1_meta_top10": 0.0,
        "1_full_top10": 0.0,
        "1_name_top10": 0.0,
        "2_dense_empty": 0.0,
        "3_raw_union": 0.0,
        "4_full_fused": 0.0,
        "4_fused_top16": 0.0,
        "5_raw_top8_counterfactual": 0.0,
        "6_postgate_top8_counterfactual": 0.0,
        "7_final_top8": 0.0,
    }

    for rec in records:
        pid = rec["prompt_id"]
        cat = rec["category"]
        if cat not in VALID_CATEGORIES:
            raise ValueError(f"Unknown category '{cat}' for {pid}")

        out = rec["output"]
        if not isinstance(out.get("top8"), list) or "gate_active" not in out:
            raise ValueError(f"Malformed output schema for {pid}")

        top8 = out["top8"]
        gate_active = bool(out["gate_active"])
        is_active, hard_violation = compute_activation(gate_active, top8)

        if hard_violation:
            hard_violations.append({"prompt_id": pid, "category": cat, "top8": top8, "reason": out.get("reason")})
        if gate_active and len(top8) == 0:
            gate_open_empty_shortlist.append({"prompt_id": pid, "category": cat, "reason": out.get("reason")})

        req_set = set(rec.get("required_skills", []))
        top8_set = set(top8)
        diag = rec.get("diagnostics") or {}

        if cat in REQUIRED_CATEGORIES:
            if not req_set:
                raise ValueError(f"Required prompt {pid} has empty required_skills")
            recall = len(req_set & top8_set) / len(req_set)
            req_recalls.append(recall)
            coverage_hits.append(1.0 if len(req_set & top8_set) > 0 else 0.0)
            req_precisions.append(len(req_set & top8_set) / len(top8) if top8 else 0.0)

            if cat == "REQUIRED_SINGLE":
                single_recalls.append(recall)
            else:
                multi_recalls.append(recall)
                cmsr_hits.append(1.0 if req_set.issubset(top8_set) else 0.0)

            has_req_gsd = bool(req_set & gsd_skills)
            if has_req_gsd:
                gsd_recalls.append(recall)
                if diag and diag.get("has_gsd_intent") is False:
                    boundary_misses.append(pid)
            else:
                non_gsd_recalls.append(recall)

            stages = diag.get("stages", {})
            for skey in stage_sums:
                pool = set(stages.get(skey, [])) if skey != "7_final_top8" else top8_set
                stage_sums[skey] += len(req_set & pool) / len(req_set)

        elif cat == "NEGATIVE_CONTROL":
            neg_total += 1
            if is_active:
                neg_activations += 1

        elif cat == "CAPABILITY_GAP":
            gap_total += 1
            if is_active:
                gap_injections += 1

        elif cat == "CROSS_PROVIDER_EDGE":
            if req_set:
                cp_recalls.append(len(req_set & top8_set) / len(req_set))
            if top8_set & gcp_skills and not (req_set & gcp_skills):
                cp_gcp_bleed += 1

    n_req = len(req_recalls)
    macro_recall = sum(req_recalls) / n_req if n_req else 0.0
    single_macro = sum(single_recalls) / len(single_recalls) if single_recalls else 0.0
    multi_macro = sum(multi_recalls) / len(multi_recalls) if multi_recalls else 0.0
    cmsr_at_8 = sum(cmsr_hits) / len(cmsr_hits) if cmsr_hits else 0.0
    coverage_at_8 = sum(coverage_hits) / len(coverage_hits) if coverage_hits else 0.0
    precision_at_8 = sum(req_precisions) / len(req_precisions) if req_precisions else 0.0
    gsd_macro = sum(gsd_recalls) / len(gsd_recalls) if gsd_recalls else 0.0
    non_gsd_macro = sum(non_gsd_recalls) / len(non_gsd_recalls) if non_gsd_recalls else 0.0

    neg_fpr = neg_activations / neg_total if neg_total else 0.0
    cap_gap_rate = gap_injections / gap_total if gap_total else 0.0
    cprr_at_8 = sum(cp_recalls) / len(cp_recalls) if cp_recalls else 0.0

    stage_recall = {
        k: (v / n_req if n_req else 0.0) for k, v in stage_sums.items()
    }

    return {
        "status": "FAIL_INVALID_RUN" if hard_violations else "VALID",
        "counts": {
            "total": len(records),
            "required": n_req,
            "single": len(single_recalls),
            "multi": len(multi_recalls),
            "negative": neg_total,
            "negative_activations": neg_activations,
            "cap_gap": gap_total,
            "cap_gap_injections": gap_injections,
            "cross_provider": len(cp_recalls),
        },
        "mandatory_metrics": {
            "macro_recall_at_8": macro_recall,
            "negative_fpr": neg_fpr,
            "cap_gap_injection_rate": cap_gap_rate,
        },
        "supplementary_metrics": {
            "single_macro_recall_at_8": single_macro,
            "multi_macro_recall_at_8": multi_macro,
            "cmsr_at_8": cmsr_at_8,
            "coverage_at_8": coverage_at_8,
            "required_precision_at_8": precision_at_8,
            "gsd_macro_recall_at_8": gsd_macro,
            "non_gsd_macro_recall_at_8": non_gsd_macro,
            "cprr_at_8": cprr_at_8,
            "cross_provider_gcp_bleed": cp_gcp_bleed,
        },
        "stage_candidate_recall": stage_recall,
        "invariants": {
            "hard_violation_count": len(hard_violations),
            "hard_violations": hard_violations,
            "gate_open_empty_shortlist_count": len(gate_open_empty_shortlist),
            "gate_open_empty_shortlist": gate_open_empty_shortlist,
            "family_boundary_miss_count": len(boundary_misses),
            "family_boundary_misses": boundary_misses,
        },
    }


def check_mandatory_gates(score_summary: dict[str, Any], p95_ms: float | None = None, strict_lt_50: bool = True) -> dict[str, Any]:
    """Verify pass/fail against binding qualitative/latency gates without rounding."""
    if score_summary["status"] != "VALID":
        return {"passes_all": False, "reason": "HARD_INVARIANT_VIOLATION"}
    m = score_summary["mandatory_metrics"]
    pass_recall = m["macro_recall_at_8"] >= 0.90
    pass_fpr = m["negative_fpr"] <= 0.10
    pass_gap = score_summary["counts"]["cap_gap_injections"] == 0
    if p95_ms is None:
        pass_lat = True
    else:
        pass_lat = (p95_ms < 50.0) if strict_lt_50 else (p95_ms <= 50.0)
    return {
        "passes_all": bool(pass_recall and pass_fpr and pass_gap and pass_lat),
        "pass_macro_recall": pass_recall,
        "pass_negative_fpr": pass_fpr,
        "pass_cap_gap": pass_gap,
        "pass_latency": pass_lat,
    }


def is_component_eligible(candidate: dict[str, Any], e0: dict[str, Any], target_metric_key: str) -> bool:
    """AMD-D8-C Tier-1 component eligibility vs E-0 baseline."""
    if candidate.get("status") == "FAIL_INVALID_RUN":
        return False
    return (
        candidate["cap_gap_injections"] == 0
        and candidate["negative_fpr"] <= 0.10
        and candidate["macro_recall"] >= e0["macro_recall"]
        and candidate[target_metric_key] > e0[target_metric_key]
    )


def select_e3_winner(e3_configs: list[dict[str, Any]], e0: dict[str, Any]) -> dict[str, Any] | None:
    """E-3 tie-break: Macro desc, FPR asc, CMSR desc, w_j asc, config_id asc."""
    eligible = [c for c in e3_configs if is_component_eligible(c, e0, "multi_macro_recall")]
    if not eligible:
        return None
    eligible.sort(key=lambda c: (-c["macro_recall"], c["negative_fpr"], -c["cmsr"], c["w_j"], c["config_id"]))
    return eligible[0]


def select_e5_composite(
    e0: dict[str, Any],
    eligible_singles: dict[str, dict[str, Any]],
    incremental_steps: list[dict[str, Any]],
) -> dict[str, Any]:
    """
    AMD-D8-C E-5 selection with fixed order step rollback & no-eligible fallback:
    - If 0 components eligible in E-1..E-4 -> retain E-0 baseline directly.
    - Otherwise evaluate cumulative steps in fixed order; reject step on safety fail or Macro < prev.
    - Compare final surviving composite vs best individual eligible single; rollback to best_single if worse.
    """
    if not eligible_singles:
        return {"selected_id": "E-0", "mode": "NO_ELIGIBLE_FALLBACK_TO_E0", **e0}

    best_single_id, best_single = max(
        eligible_singles.items(),
        key=lambda kv: (kv[1]["macro_recall"], -kv[1]["negative_fpr"], kv[1].get("cmsr", 0.0), kv[0]),
    )

    accepted = None
    step_log = []
    for step in incremental_steps:
        safe = (
            step.get("status") != "FAIL_INVALID_RUN"
            and step["cap_gap_injections"] == 0
            and step["negative_fpr"] <= 0.10
        )
        prev_macro = e0["macro_recall"] if accepted is None else accepted["macro_recall"]
        if safe and step["macro_recall"] >= prev_macro:
            accepted = step
            step_log.append({"step": step["config_id"], "action": "ACCEPT", "macro": step["macro_recall"]})
        else:
            step_log.append({"step": step["config_id"], "action": "ROLLBACK", "macro": step["macro_recall"]})

    if accepted is None or accepted["macro_recall"] < best_single["macro_recall"]:
        return {
            "selected_id": best_single_id,
            "mode": f"ROLLBACK_TO_BEST_SINGLE_{best_single_id}",
            "step_log": step_log,
            **best_single,
        }

    return {
        "selected_id": accepted["config_id"],
        "mode": "COMPOSITE_ACCEPTED",
        "step_log": step_log,
        **accepted,
    }


def select_e6_candidate(e6_configs: list[dict[str, Any]], strict_lt_50: bool = True) -> dict[str, Any]:
    """
    AMD-D8-C bounded 6-config E-6 selection & mandatory infeasibility stop rule:
    If 0/6 feasible -> NO_FREEZE_DO_NOT_CONSUME_DEV_EXT.
    """
    feasible = []
    for c in e6_configs:
        lat_ok = (c["p95_ms"] < 50.0) if strict_lt_50 else (c["p95_ms"] <= 50.0)
        if (
            c.get("status") != "FAIL_INVALID_RUN"
            and c["cap_gap_injections"] == 0
            and c["negative_fpr"] <= 0.10
            and c["macro_recall"] >= 0.90
            and lat_ok
        ):
            feasible.append(c)

    if not feasible:
        return {
            "status": "INFEASIBLE",
            "action": "NO_FREEZE_DO_NOT_CONSUME_DEV_EXT",
            "selected": None,
        }

    feasible.sort(
        key=lambda c: (
            -c["macro_recall"],
            c["negative_fpr"],
            -c.get("cmsr", 0.0),
            not c.get("is_unchanged_v4_thresholds", False),
            c["config_id"],
        )
    )
    return {
        "status": "FEASIBLE",
        "action": "FREEZE_CANDIDATE_FOR_E7",
        "selected": feasible[0],
    }
