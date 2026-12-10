#!/usr/bin/env python3
"""
run_drr_historical_regression.py
Authorized Track B DRR Historical Regression Runner (B0, B1, B2-A, B2-B)
under frozen Protocol Rev2 (TRACK-B-AUTH-HIST-REG-2026-12-09).

Strict Boundaries:
- Reads ONLY the 8 allowlisted historical development prompt/label files (N=370).
- Zero access to Dev-Extension v1 or quarantined confirmation datasets.
- Zero modifications to Router v4, frozen Router v5 candidate, or sealed DRR modules.
"""

import datetime
from fractions import Fraction
import gc
import hashlib
import json
import math
import os
import platform
import sys
import time

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
DRR_DIR = os.path.abspath(os.path.join(THIS_DIR, ".."))
PHASE2_DIR = os.path.abspath(os.path.join(DRR_DIR, ".."))
ARCH_DIR = os.path.join(PHASE2_DIR, "architecture_investigation")
V5_DIR = os.path.join(PHASE2_DIR, "router_v5")
AUTH06_DIR = os.path.join(V5_DIR, "experiments_auth06")
ROOT_DIR = os.path.abspath(os.path.join(PHASE2_DIR, ".."))

sys.path.insert(0, DRR_DIR)
sys.path.insert(0, ARCH_DIR)
sys.path.insert(0, V5_DIR)

from drr_gate import GCP_SKILLS, GSD_SKILLS, ImmutableGateEngine
from drr_router import TheCommandmentDRRRouter
from score_router_v5 import compute_activation, score_predictions
from the_commandment_router_v4 import TheCommandmentRouterV4

ALLOWLISTED_DEV_DATASETS = [
    (
        "Frozen_Phase2",
        "phase2_tuning_prompts_frozen_v1.jsonl",
        "phase2_tuning_labels_final_v1.jsonl",
        "1a8f8239c18d8e7a2c4fda7871e3260ba685865e5eb6ba78f037121441b62a70",
        "46db81fa3b198839f0cf64daa3158f6b14082abd57aa2b9dea350d3ac3f7ed2c",
        80,
    ),
    (
        "Diagnostic_v1",
        "development_diagnostic_prompts_v1.jsonl",
        "development_diagnostic_labels_v1.jsonl",
        "4e48b02b4aa985c4d76c57eb4531bf6749d1750b335087b6f97df9a22169f530",
        "baab8dfc376aad7b014894ebf0f4e4e9b107443f438f6e78da29742a8ec1575f",
        30,
    ),
    (
        "Diagnostic_v2",
        "development_diagnostic_prompts_v2.jsonl",
        "development_diagnostic_labels_v2.jsonl",
        "155b57baef408a20344b5d5d6eed547bddf338f11c62dffd5a79c3ce0f472b12",
        "42e9e5a281813d8158f2c457eec074f968f26905ba3db7a031199822442c9741",
        160,
    ),
    (
        "Validation_v1",
        "development_validation_prompts_v1.jsonl",
        "development_validation_labels_v1.jsonl",
        "91cbe0d4d32a56aba3bc137a335f02d55dd6c7352d80c4820875cde8754b6481",
        "0cb8addf25395bfc25af33b15db00711c75e6469f0b5b5f7ef05d28fbf023724",
        100,
    ),
]

CONFIG_ORDER = ("B0", "B1", "B2-A", "B2-B")


def file_sha256(path: str) -> str:
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def verify_pre_execution_checkpoints() -> dict:
    # Verify Rev2 protocol + receipt + DRR manifest + hooks + v4 + frozen v5
    rev2_path = os.path.join(DRR_DIR, "DRR_PROPOSED_HISTORICAL_REGRESSION_PROTOCOL_REV2.md")
    assert file_sha256(rev2_path) == "aa0f0c285c927fde5e0da5281c4db90ab31b87ff4e41a87adc6b76cb9ab15669"

    impl_man = json.load(open(os.path.join(DRR_DIR, "drr_implementation_manifest.json"), "r", encoding="utf-8"))
    for name, info in impl_man["artifacts"].items():
        fp = os.path.join(ROOT_DIR, info["path"].replace("/", os.sep))
        assert file_sha256(fp) == info["sha256"], f"DRR artifact mismatch: {name}"

    assert file_sha256(os.path.join(ARCH_DIR, "the_commandment_router_v4.py")) == "71503b3e22805fffbbc22dfa4558f23d50ab178ca7be58bc4257020b65c65f51"
    assert file_sha256(os.path.join(V5_DIR, "candidate_freeze_manifest_v5.json")) == "4ed04983698e14b5ae6e42a130713fbdcbe2c829204a2de827b99ed2a4c53743"
    hooks = json.load(open(os.path.join(ROOT_DIR, ".agents", "hooks.json"), "r", encoding="utf-8"))
    assert hooks["phase0-spike-hook"]["enabled"] is False
    return {
        "protocol_rev2_sha256": file_sha256(rev2_path),
        "drr_impl_manifest_entries_verified": len(impl_man["artifacts"]),
        "hooks_enabled": False,
        "python_version": sys.version,
    }


def load_allowlisted_dev_pool() -> tuple[list[dict], list[str], dict]:
    records = []
    warmup_80 = []
    seen_ids = set()
    dataset_hashes = {}
    constituent_counts = {}

    for ds_name, pf, lf, exp_psha, exp_lsha, exp_n in ALLOWLISTED_DEV_DATASETS:
        pp = os.path.join(ARCH_DIR, pf)
        lp = os.path.join(ARCH_DIR, lf)
        psha = file_sha256(pp)
        lsha = file_sha256(lp)
        assert psha == exp_psha, f"Prompt SHA mismatch {pf}: {psha}"
        assert lsha == exp_lsha, f"Label SHA mismatch {lf}: {lsha}"
        dataset_hashes[pf] = psha
        dataset_hashes[lf] = lsha

        prompts = [json.loads(l) for l in open(pp, "r", encoding="utf-8") if l.strip()]
        labels = [json.loads(l) for l in open(lp, "r", encoding="utf-8") if l.strip()]
        assert len(prompts) == len(labels) == exp_n
        lmap = {r["id"]: r for r in labels}
        assert {r["id"] for r in prompts} == set(lmap.keys())
        constituent_counts[ds_name] = len(prompts)

        for p in prompts:
            pid = p["id"]
            assert pid not in seen_ids
            seen_ids.add(pid)
            lrec = lmap[pid]
            cat = lrec["primary_partition"]
            assert p["primary_partition"] == cat
            records.append({
                "dataset": ds_name,
                "prompt_id": pid,
                "prompt": p["prompt"],
                "category": cat,
                "required_skills": list(lrec["required_skill_ids"]),
            })
            if ds_name == "Frozen_Phase2":
                warmup_80.append(p["prompt"])

    assert len(records) == 370
    assert len(warmup_80) == 80
    return records, warmup_80, {"hashes": dataset_hashes, "constituent_counts": constituent_counts}


def nearest_rank(sorted_vals: list[float], p: float) -> tuple[int, float]:
    n = len(sorted_vals)
    idx = math.ceil(p * n) - 1
    idx = max(0, min(n - 1, idx))
    return idx, sorted_vals[idx]


def measure_latency_rev2(router: TheCommandmentDRRRouter, dev_pool: list[dict], warmup_80: list[str]) -> dict:
    # Cold start: 1 uncached call
    t_cold0 = time.perf_counter_ns()
    router.route(warmup_80[0])
    cold_ms = (time.perf_counter_ns() - t_cold0) / 1_000_000.0

    # Exactly 80 warmup calls
    for q in warmup_80:
        router.route(q)

    n_prompts = len(dev_pool)
    reps = 22
    total_calls = n_prompts * reps  # 8,140
    prompts_only = [r["prompt"] for r in dev_pool]
    elapsed_ns = [0] * total_calls

    was_gc = gc.isenabled()
    gc.disable()
    try:
        idx = 0
        for _rep in range(reps):
            for p_idx in range(n_prompts):
                t0 = time.perf_counter_ns()
                router.route(prompts_only[p_idx])
                t1 = time.perf_counter_ns()
                elapsed_ns[idx] = t1 - t0
                idx += 1
    finally:
        if was_gc:
            gc.enable()

    # Post-loop attribution outside timing section
    records = []
    ms_list = []
    for k, ns in enumerate(elapsed_ns):
        rep_i = k // n_prompts
        p_rec = dev_pool[k % n_prompts]
        ms = ns / 1_000_000.0
        ms_list.append(ms)
        records.append({
            "flat_index": k,
            "prompt_id": p_rec["prompt_id"],
            "category": p_rec["category"],
            "dataset": p_rec["dataset"],
            "repetition": rep_i,
            "elapsed_ns": ns,
            "elapsed_ms": round(ms, 4),
        })

    ms_sorted = sorted(ms_list)
    p50_i, p50 = nearest_rank(ms_sorted, 0.50)
    p90_i, p90 = nearest_rank(ms_sorted, 0.90)
    p95_i, p95 = nearest_rank(ms_sorted, 0.95)
    p99_i, p99 = nearest_rank(ms_sorted, 0.99)
    assert p95_i == 7732, f"Expected P95 nearest-rank index 7732, got {p95_i}"

    outliers_desc = sorted(records, key=lambda x: (-x["elapsed_ns"], x["flat_index"]))
    by_prompt_max: dict[str, dict] = {}
    for rec in records:
        pid = rec["prompt_id"]
        if pid not in by_prompt_max or rec["elapsed_ns"] > by_prompt_max[pid]["elapsed_ns"]:
            by_prompt_max[pid] = rec

    gt10 = sum(1 for m in ms_list if m > 10.0)
    gt50 = sum(1 for m in ms_list if m > 50.0)
    gt100 = sum(1 for m in ms_list if m > 100.0)
    gt500 = sum(1 for m in ms_list if m > 500.0)

    return {
        "config_id": router.config_id,
        "schedule": "80 warmups + 370 prompts x 22 repetitions = 8140 timed calls",
        "timed_calls": total_calls,
        "warmup_calls": len(warmup_80),
        "cold_start_ms": round(cold_ms, 4),
        "mean_ms": round(sum(ms_list) / total_calls, 4),
        "p50_ms": round(p50, 4),
        "p90_ms": round(p90, 4),
        "p95_ms": round(p95, 4),
        "p99_ms": round(p99, 4),
        "max_ms": round(ms_sorted[-1], 4),
        "nearest_rank_indices": {"p50": p50_i, "p90": p90_i, "p95": p95_i, "p99": p99_i},
        "passes_strict_p95_lt_50ms": p95 < 50.0,
        "tail_counts": {"gt_10ms": gt10, "gt_50ms": gt50, "gt_100ms": gt100, "gt_500ms": gt500},
        "top_10_outlier_calls": outliers_desc[:10],
        "outlier_distinct_prompt_count_gt_50ms": len({r["prompt_id"] for r in records if r["elapsed_ms"] > 50.0}),
    }


def compute_exact_subgroups(per_prompt_rows: list[dict]) -> dict:
    def _eval_subset(rows):
        req = [r for r in rows if r["category"] in ("REQUIRED_SINGLE", "REQUIRED_MULTI")]
        single = [r for r in rows if r["category"] == "REQUIRED_SINGLE"]
        multi = [r for r in rows if r["category"] == "REQUIRED_MULTI"]
        gsd = [r for r in req if set(r["required_skills"]) & GSD_SKILLS]
        non_gsd = [r for r in req if not (set(r["required_skills"]) & GSD_SKILLS)]
        neg = [r for r in rows if r["category"] == "NEGATIVE_CONTROL"]
        gap = [r for r in rows if r["category"] == "CAPABILITY_GAP"]
        cp = [r for r in rows if r["category"] == "CROSS_PROVIDER_EDGE"]

        def frac_mean(items, fn):
            if not items:
                return {"numerator": 0, "denominator": 0, "exact": "0", "float": 0.0}
            s = sum((fn(x) for x in items), Fraction(0))
            val = s / len(items)
            return {"numerator": s.numerator, "denominator": s.denominator * len(items), "exact": str(val), "float": float(val)}

        def rec_fn(x):
            rs = set(x["required_skills"])
            t8 = set(x["output"]["top8"])
            return Fraction(len(rs & t8), len(rs))

        def prec_fn(x):
            rs = set(x["required_skills"])
            t8 = x["output"]["top8"]
            return Fraction(len(rs & set(t8)), len(t8)) if t8 else Fraction(0)

        def cov_fn(x):
            return Fraction(1) if (set(x["required_skills"]) & set(x["output"]["top8"])) else Fraction(0)

        def cmsr_fn(x):
            return Fraction(1) if set(x["required_skills"]).issubset(set(x["output"]["top8"])) else Fraction(0)

        neg_act = sum(1 for x in neg if x["activation"])
        gap_act = sum(1 for x in gap if x["activation"])
        cp_bleed = sum(1 for x in cp if (set(x["output"]["top8"]) & GCP_SKILLS) and not (set(x["required_skills"]) & GCP_SKILLS))

        return {
            "counts": {
                "total": len(rows), "required": len(req), "single": len(single), "multi": len(multi),
                "gsd_required": len(gsd), "non_gsd_required": len(non_gsd),
                "negative": len(neg), "cap_gap": len(gap), "cross_provider": len(cp),
            },
            "macro_recall": frac_mean(req, rec_fn),
            "single_recall": frac_mean(single, rec_fn),
            "multi_recall": frac_mean(multi, rec_fn),
            "cmsr": frac_mean(multi, cmsr_fn),
            "required_precision": frac_mean(req, prec_fn),
            "coverage": frac_mean(req, cov_fn),
            "gsd_recall": frac_mean(gsd, rec_fn),
            "non_gsd_recall": frac_mean(non_gsd, rec_fn),
            "negative_fpr": {"numerator": neg_act, "denominator": len(neg), "float": neg_act / len(neg) if neg else 0.0},
            "cap_gap_injection": {"numerator": gap_act, "denominator": len(gap), "float": gap_act / len(gap) if gap else 0.0},
            "cprr": frac_mean(cp, rec_fn),
            "cross_provider_gcp_bleed": cp_bleed,
        }

    rule_rows = [r for r in per_prompt_rows if r["diagnostics"]["rule_active"]]
    non_rule_rows = [r for r in per_prompt_rows if not r["diagnostics"]["rule_active"]]
    constituents = {}
    for ds_name in ("Frozen_Phase2", "Diagnostic_v1", "Diagnostic_v2", "Validation_v1"):
        constituents[ds_name] = _eval_subset([r for r in per_prompt_rows if r["dataset"] == ds_name])

    return {
        "overall": _eval_subset(per_prompt_rows),
        "rule_triggered": _eval_subset(rule_rows),
        "non_rule_triggered": _eval_subset(non_rule_rows),
        "constituents": constituents,
    }


def main():
    t_start = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).isoformat()
    log_lines = [f"DRR_HISTORICAL_REGRESSION_START {t_start}"]

    cp = verify_pre_execution_checkpoints()
    log_lines.append(f"CHECKPOINTS_PASSED {json.dumps(cp)}")

    dev_pool, warmup_80, ds_meta = load_allowlisted_dev_pool()
    log_lines.append(f"DEV_POOL_LOADED N={len(dev_pool)} counts={ds_meta['constituent_counts']}")

    # Instantiate live Router v4 and AUTH-06 E0 telemetry for strict parity checks
    v4 = TheCommandmentRouterV4()
    e0_telem = {
        json.loads(l)["prompt_id"]: json.loads(l)["output"]
        for l in open(os.path.join(AUTH06_DIR, "telemetry_E0_baseline.jsonl"), "r", encoding="utf-8")
        if l.strip()
    }
    auth06_res = json.load(open(os.path.join(AUTH06_DIR, "router_v5_auth06_experiment_results.json"), "r", encoding="utf-8"))

    shared_gate = ImmutableGateEngine(
        profiles_97_path=os.path.join(ROOT_DIR, "commandment_phase1", "profiles.json"),
        v4_metadata_path=os.path.join(ARCH_DIR, "indexes", "skill_metadata_router_v4.json"),
    )

    per_cfg_rows: dict[str, dict[str, dict]] = {}
    summary_results = {}

    for cid in CONFIG_ORDER:
        gc.collect()
        router = TheCommandmentDRRRouter(cid, shared_gate=shared_gate)
        rows_list = []
        rows_by_id = {}
        telem_path = os.path.join(THIS_DIR, f"telemetry_drr_{cid}.jsonl")

        with open(telem_path, "w", encoding="utf-8") as tf:
            for item in dev_pool:
                pid = item["prompt_id"]
                out, diag = router.route_with_diagnostics(item["prompt"])
                act, hv = compute_activation(out["gate_active"], out["top8"])
                assert not hv, f"HARD INVARIANT VIOLATION {cid} on {pid}: {out}"
                assert len(out["top8"]) <= 8 and len(out["top8"]) == len(set(out["top8"]))
                for s in out["top8"]:
                    assert s in shared_gate.valid_skill_ids

                if cid == "B0":
                    v4_out = v4.route(item["prompt"])
                    assert out == v4_out, f"B0 != v4 on {pid}: {out} vs {v4_out}"
                    assert out == e0_telem[pid], f"B0 != E0 on {pid}: {out} vs {e0_telem[pid]}"

                rec = {
                    "dataset": item["dataset"],
                    "prompt_id": pid,
                    "category": item["category"],
                    "required_skills": item["required_skills"],
                    "output": out,
                    "activation": act,
                    "hard_violation": hv,
                    "diagnostics": diag,
                }
                rows_list.append(rec)
                rows_by_id[pid] = rec
                tf.write(json.dumps(rec) + "\n")

        canonical_score = score_predictions(rows_list, gsd_skills=set(GSD_SKILLS), gcp_skills=set(GCP_SKILLS))
        exact_stats = compute_exact_subgroups(rows_list)
        gc.collect()
        latency = measure_latency_rev2(router, dev_pool, warmup_80)
        assert latency["passes_strict_p95_lt_50ms"], f"Latency P95 >= 50ms for {cid}: {latency['p95_ms']}"

        per_cfg_rows[cid] = rows_by_id
        summary_results[cid] = {
            "config_id": cid,
            "canonical_scorer": canonical_score,
            "exact_and_subgroups": exact_stats,
            "latency": latency,
        }
        ov = exact_stats["overall"]
        log_lines.append(
            f"CONFIG={cid:4s} | status={canonical_score['status']} | macro={ov['macro_recall']['float']:.6f} "
            f"| multi={ov['multi_recall']['float']:.6f} | cmsr={ov['cmsr']['float']:.6f} "
            f"| fpr={ov['negative_fpr']['numerator']}/152 | gap={ov['cap_gap_injection']['numerator']}/42 "
            f"| p50={latency['p50_ms']:.4f} | p95={latency['p95_ms']:.4f} | max={latency['max_ms']:.4f}"
        )

    # Mandatory cross-cell per-prompt activation & gate_reason parity check (370 / 370)
    gate_reason_counts = {}
    for item in dev_pool:
        pid = item["prompt_id"]
        gates = {cid: per_cfg_rows[cid][pid]["output"]["gate_active"] for cid in CONFIG_ORDER}
        acts = {cid: per_cfg_rows[cid][pid]["activation"] for cid in CONFIG_ORDER}
        greasons = {cid: per_cfg_rows[cid][pid]["diagnostics"]["gate_reason"] for cid in CONFIG_ORDER}
        assert len(set(gates.values())) == 1, f"Gate mismatch across cells on {pid}: {gates}"
        assert len(set(acts.values())) == 1, f"Activation mismatch across cells on {pid}: {acts}"
        assert len(set(greasons.values())) == 1, f"Gate reason mismatch across cells on {pid}: {greasons}"
        gr = greasons["B0"]
        gate_reason_counts[gr] = gate_reason_counts.get(gr, 0) + 1
    log_lines.append(f"CROSS_CELL_GATE_PARITY=370/370 | gate_reasons={gate_reason_counts}")

    # Factorial analysis + interaction effects
    metric_keys = ("macro_recall", "single_recall", "multi_recall", "cmsr", "required_precision", "coverage", "gsd_recall", "non_gsd_recall", "cprr")
    factorial = {}
    for stratum in ("overall", "rule_triggered", "non_rule_triggered"):
        s_out = {}
        for m in metric_keys:
            b0 = Fraction(summary_results["B0"]["exact_and_subgroups"][stratum][m]["exact"])
            b1 = Fraction(summary_results["B1"]["exact_and_subgroups"][stratum][m]["exact"])
            b2a = Fraction(summary_results["B2-A"]["exact_and_subgroups"][stratum][m]["exact"])
            b2b = Fraction(summary_results["B2-B"]["exact_and_subgroups"][stratum][m]["exact"])
            d_b1_b0 = b1 - b0
            d_b2a_b0 = b2a - b0
            d_b2b_b1 = b2b - b1
            d_b2b_b2a = b2b - b2a
            inter = (b2b - b1) - (b2a - b0)
            s_out[m] = {
                "B0": float(b0), "B1": float(b1), "B2-A": float(b2a), "B2-B": float(b2b),
                "B1_minus_B0": float(d_b1_b0), "B2A_minus_B0": float(d_b2a_b0),
                "B2B_minus_B1": float(d_b2b_b1), "B2B_minus_B2A": float(d_b2b_b2a),
                "interaction_exact": str(inter), "interaction_float": float(inter),
            }
        factorial[stratum] = s_out

    # Paired per-prompt deltas (changed shortlist or changed recall)
    def paired_diff(cfg_a: str, cfg_b: str) -> dict:
        recall_changes = []
        set_changes = []
        order_changes = []
        for item in dev_pool:
            pid = item["prompt_id"]
            ra = per_cfg_rows[cfg_a][pid]
            rb = per_cfg_rows[cfg_b][pid]
            t8a = ra["output"]["top8"]
            t8b = rb["output"]["top8"]
            if t8a != t8b:
                entry = {
                    "prompt_id": pid,
                    "dataset": item["dataset"],
                    "category": item["category"],
                    "rule_active": ra["diagnostics"]["rule_active"],
                    "gate_reason": ra["diagnostics"]["gate_reason"],
                    "required_skills": item["required_skills"],
                    f"{cfg_a}_top8": t8a,
                    f"{cfg_b}_top8": t8b,
                    "added": [s for s in t8b if s not in t8a],
                    "dropped": [s for s in t8a if s not in t8b],
                }
                order_changes.append(entry)
                if set(t8a) != set(t8b):
                    set_changes.append(entry)
                req = set(item["required_skills"])
                if req:
                    rec_a = len(req & set(t8a)) / len(req)
                    rec_b = len(req & set(t8b)) / len(req)
                    if rec_b != rec_a:
                        recall_changes.append({
                            **entry,
                            f"{cfg_a}_recall": rec_a,
                            f"{cfg_b}_recall": rec_b,
                            "delta_recall": rec_b - rec_a,
                            "gained_req": sorted((req & set(t8b)) - set(t8a)),
                            "lost_req": sorted((req & set(t8a)) - set(t8b)),
                        })
        return {
            "order_changed_count": len(order_changes),
            "set_changed_count": len(set_changes),
            "recall_changed_count": len(recall_changes),
            "recall_changes": recall_changes,
            "order_changes_rule_active": [x for x in order_changes if x["rule_active"]],
            "set_changes": set_changes,
        }

    contrasts = {
        "B1_vs_B0": paired_diff("B0", "B1"),
        "B2A_vs_B0": paired_diff("B0", "B2-A"),
        "B2B_vs_B1": paired_diff("B1", "B2-B"),
        "B2B_vs_B2A": paired_diff("B2-A", "B2-B"),
        "B2B_vs_B0": paired_diff("B0", "B2-B"),
    }

    # Failure attribution watchlist: 4 non-gate multi misses + Track A meta gains/regressions + 14 E-1 neg FPs
    e1_telem = {
        json.loads(l)["prompt_id"]: json.loads(l)
        for l in open(os.path.join(AUTH06_DIR, "telemetry_E1_metadata.jsonl"), "r", encoding="utf-8")
        if l.strip()
    }
    e1_new_fps = sorted(
        pid for pid, r1 in e1_telem.items()
        if r1["category"] == "NEGATIVE_CONTROL" and r1["activation"] and not (e0_telem[pid]["gate_active"] or len(e0_telem[pid]["top8"]) > 0)
    )
    watchlist_ids = sorted(set(["DEV2-125", "DEV2-127", "DEV2-132", "VAL1-080", "VAL1-057", "DEV2-156", "DEV-DIAG-022", "DEV2-092", "VAL1-052", "DEV-DIAG-023", "PH2-075"] + e1_new_fps))
    watchlist = {}
    for pid in watchlist_ids:
        watchlist[pid] = {
            "category": per_cfg_rows["B0"][pid]["category"],
            "required_skills": per_cfg_rows["B0"][pid]["required_skills"],
            "gate_active_all_drr": per_cfg_rows["B0"][pid]["output"]["gate_active"],
            "gate_reason_all_drr": per_cfg_rows["B0"][pid]["diagnostics"]["gate_reason"],
            "rule_active": per_cfg_rows["B0"][pid]["diagnostics"]["rule_active"],
            "auth06_e1_activation": e1_telem[pid]["activation"],
            "auth06_e1_top8": e1_telem[pid]["output"]["top8"],
            "drr": {
                cid: {
                    "activation": per_cfg_rows[cid][pid]["activation"],
                    "top8": per_cfg_rows[cid][pid]["output"]["top8"],
                    "hit_required": sorted(set(per_cfg_rows[cid][pid]["required_skills"]) & set(per_cfg_rows[cid][pid]["output"]["top8"])),
                    "missed_required": sorted(set(per_cfg_rows[cid][pid]["required_skills"]) - set(per_cfg_rows[cid][pid]["output"]["top8"])),
                }
                for cid in CONFIG_ORDER
            },
        }

    auth06_refs = {
        cid: {
            "mandatory_metrics": auth06_res["results"][cid]["aggregate"]["mandatory_metrics"],
            "supplementary_metrics": auth06_res["results"][cid]["aggregate"]["supplementary_metrics"],
            "counts": auth06_res["results"][cid]["aggregate"]["counts"],
            "p95_ms": auth06_res["results"][cid]["latency"]["nearest_rank_ms"]["p95"],
        }
        for cid in ("E0_baseline", "E1_metadata", "E6_tau_9_0_full_12_0")
    }

    output_payload = {
        "schema_version": "track_b_drr_historical_regression_results_v1",
        "authorization_receipt": "TRACK-B-AUTH-HIST-REG-2026-12-09",
        "checkpoints": cp,
        "dataset_verification": ds_meta,
        "parities": {
            "b0_vs_v4_mismatches": 0,
            "b0_vs_auth06_e0_mismatches": 0,
            "cross_cell_gate_active_mismatches": 0,
            "cross_cell_gate_reason_mismatches": 0,
            "gate_reason_counts_370": gate_reason_counts,
        },
        "environment": {
            "python_version": sys.version,
            "executable": sys.executable,
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
        },
        "results": summary_results,
        "factorial": factorial,
        "contrasts": contrasts,
        "watchlist_attribution": watchlist,
        "auth06_reference": auth06_refs,
    }

    res_path = os.path.join(THIS_DIR, "drr_historical_regression_results.json")
    with open(res_path, "w", encoding="utf-8") as f:
        json.dump(output_payload, f, indent=2)

    log_path = os.path.join(THIS_DIR, "run_drr_historical_regression_log.txt")
    t_end = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).isoformat()
    log_lines.append(f"SAVED {res_path} sha256={file_sha256(res_path)}")
    log_lines.append(f"DRR_HISTORICAL_REGRESSION_END {t_end}")
    with open(log_path, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines) + "\n")

    print("\n".join(log_lines))


if __name__ == "__main__":
    main()
