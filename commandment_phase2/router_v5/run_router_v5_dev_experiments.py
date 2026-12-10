#!/usr/bin/env python3
"""
run_router_v5_dev_experiments.py
Authorized AUTH-06 Development Experiment Runner (E-0 through E-6 ONLY)
Strict dataset boundary: Historical Dev Pool (N=370, N_req=154).
Zero access to Dev-Extension v1 (E-7) or quarantined confirmation suites.
"""

from fractions import Fraction
import hashlib
import json
import os
import sys
import time

V5_DIR = os.path.dirname(os.path.abspath(__file__))
PHASE2_DIR = os.path.abspath(os.path.join(V5_DIR, ".."))
ARCH_DIR = os.path.join(PHASE2_DIR, "architecture_investigation")
ROOT_DIR = os.path.abspath(os.path.join(PHASE2_DIR, ".."))
OUT_DIR = os.path.join(V5_DIR, "experiments_auth06")

sys.path.insert(0, V5_DIR)
sys.path.insert(0, ARCH_DIR)

from benchmark_latency_v5 import run_latency_benchmark
from score_router_v5 import (
    check_mandatory_gates,
    compute_activation,
    score_predictions,
    select_e5_composite,
    select_e6_candidate,
)
from the_commandment_router_v4 import TheCommandmentRouterV4
from the_commandment_router_v5 import TheCommandmentRouterV5


DEV_DATASETS = [
    (
        "Frozen_Phase2",
        "phase2_tuning_prompts_frozen_v1.jsonl",
        "phase2_tuning_labels_final_v1.jsonl",
        "1a8f8239c18d8e7a2c4fda7871e3260ba685865e5eb6ba78f037121441b62a70",
        "46db81fa3b198839f0cf64daa3158f6b14082abd57aa2b9dea350d3ac3f7ed2c",
    ),
    (
        "Diagnostic_v1",
        "development_diagnostic_prompts_v1.jsonl",
        "development_diagnostic_labels_v1.jsonl",
        "4e48b02b4aa985c4d76c57eb4531bf6749d1750b335087b6f97df9a22169f530",
        "baab8dfc376aad7b014894ebf0f4e4e9b107443f438f6e78da29742a8ec1575f",
    ),
    (
        "Diagnostic_v2",
        "development_diagnostic_prompts_v2.jsonl",
        "development_diagnostic_labels_v2.jsonl",
        "155b57baef408a20344b5d5d6eed547bddf338f11c62dffd5a79c3ce0f472b12",
        "42e9e5a281813d8158f2c457eec074f968f26905ba3db7a031199822442c9741",
    ),
    (
        "Validation_v1",
        "development_validation_prompts_v1.jsonl",
        "development_validation_labels_v1.jsonl",
        "91cbe0d4d32a56aba3bc137a335f02d55dd6c7352d80c4820875cde8754b6481",
        "0cb8addf25395bfc25af33b15db00711c75e6469f0b5b5f7ef05d28fbf023724",
    ),
]


def load_verified_dev_pool() -> tuple[list[dict], list[str], dict]:
    records = []
    latency_prompts_80 = []
    seen_ids = set()
    dataset_hashes = {}

    for ds_name, pf, lf, exp_psha, exp_lsha in DEV_DATASETS:
        pp = os.path.join(ARCH_DIR, pf)
        lp = os.path.join(ARCH_DIR, lf)
        psha = hashlib.sha256(open(pp, "rb").read()).hexdigest()
        lsha = hashlib.sha256(open(lp, "rb").read()).hexdigest()
        assert psha == exp_psha, f"Prompt SHA mismatch for {pf}: {psha}"
        assert lsha == exp_lsha, f"Label SHA mismatch for {lf}: {lsha}"
        dataset_hashes[pf] = psha
        dataset_hashes[lf] = lsha

        prompts = [json.loads(l) for l in open(pp, "r", encoding="utf-8") if l.strip()]
        labels = [json.loads(l) for l in open(lp, "r", encoding="utf-8") if l.strip()]
        lmap = {r["id"]: r for r in labels}
        assert len(prompts) == len(labels) and {r["id"] for r in prompts} == set(lmap.keys())

        for p in prompts:
            pid = p["id"]
            assert pid not in seen_ids, f"Duplicate prompt ID across dev pool: {pid}"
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
                latency_prompts_80.append(p["prompt"])

    assert len(records) == 370
    assert len(latency_prompts_80) == 80
    return records, latency_prompts_80, dataset_hashes


def evaluate_config(
    config_id: str,
    router_kwargs: dict,
    dev_pool: list[dict],
    latency_prompts_80: list[str],
    e0_per_prompt: dict | None = None,
) -> dict:
    def factory():
        return TheCommandmentRouterV5(**router_kwargs)

    router = factory()
    eval_records = []
    telemetry_rows = []

    decomp_counts = {}
    exp_gate_shifts = {"raw_closed_expanded_open": 0, "raw_open_expanded_closed": 0}
    starvation_prompts = 0
    starvation_skills_total = 0
    secondary_retained_prompts = 0
    gsd_intent_open_prompts = 0
    gsd_intent_top8_gen_slots = 0
    gsd_intent_top8_gsd_slots = 0
    rule_injected_in_top8 = 0
    total_gate_active = 0

    for item in dev_pool:
        out, diag = router.route_with_diagnostics(item["prompt"])
        if out["gate_active"]:
            total_gate_active += 1

        dr = diag.get("decomp_reason", "UNKNOWN")
        decomp_counts[dr] = decomp_counts.get(dr, 0) + 1

        exp_diag = diag.get("expanded_gate_counterfactual")
        if exp_diag is not None:
            if (not out["gate_active"]) and exp_diag["gate_active_expanded"]:
                exp_gate_shifts["raw_closed_expanded_open"] += 1
            elif out["gate_active"] and (not exp_diag["gate_active_expanded"]):
                exp_gate_shifts["raw_open_expanded_closed"] += 1

        starved = diag.get("secondary_only_starved", [])
        retained = diag.get("secondary_only_retained_top8", [])
        if starved:
            starvation_prompts += 1
            starvation_skills_total += len(starved)
        if retained:
            secondary_retained_prompts += 1

        if diag.get("has_gsd_intent") and out["top8"]:
            gsd_intent_open_prompts += 1
            gsd_slots = sum(1 for s in out["top8"] if s in router.GSD_SKILLS)
            gsd_intent_top8_gsd_slots += gsd_slots
            gsd_intent_top8_gen_slots += len(out["top8"]) - gsd_slots

        # Rule injection check (skills fired by Q0 rule rules present in top8)
        intent_raw = router._detect_intent_rules(item["prompt"].lower())
        if any(s in out["top8"] for s in intent_raw):
            rule_injected_in_top8 += 1

        rec = {
            "dataset": item["dataset"],
            "prompt_id": item["prompt_id"],
            "category": item["category"],
            "required_skills": item["required_skills"],
            "output": out,
            "diagnostics": diag,
        }
        eval_records.append(rec)

        act, viol = compute_activation(out["gate_active"], out["top8"])
        telemetry_rows.append({
            "dataset": item["dataset"],
            "prompt_id": item["prompt_id"],
            "category": item["category"],
            "required_skills": item["required_skills"],
            "output": out,
            "activation": act,
            "hard_violation": viol,
            "decomp_reason": dr,
            "M": diag.get("M", 0),
            "has_gsd_intent": diag.get("has_gsd_intent", False),
            "fired_synonyms_q0": diag.get("fired_synonyms_q0", []),
            "expanded_gate_counterfactual": exp_diag,
            "secondary_only_starved": starved,
            "secondary_only_retained_top8": retained,
            "stages": diag.get("stages", {}),
        })

    # Write per-prompt telemetry JSONL
    telem_path = os.path.join(OUT_DIR, f"telemetry_{config_id}.jsonl")
    with open(telem_path, "w", encoding="utf-8") as f:
        for row in telemetry_rows:
            f.write(json.dumps(row) + "\n")

    agg = score_predictions(eval_records, router.GSD_SKILLS, router.GCP_SKILLS)

    # Constituent dataset breakdown
    constituents = {}
    for ds_name, _, _, _, _ in DEV_DATASETS:
        sub = [r for r in eval_records if r["dataset"] == ds_name]
        constituents[ds_name] = score_predictions(sub, router.GSD_SKILLS, router.GCP_SKILLS)

    # Paired deltas vs E-0 if available
    deltas = None
    if e0_per_prompt is not None:
        improved_req = 0
        regressed_req = 0
        unchanged_req = 0
        by_cat = {}
        for row in telemetry_rows:
            pid = row["prompt_id"]
            cat = row["category"]
            prev = e0_per_prompt[pid]
            if cat in ("REQUIRED_SINGLE", "REQUIRED_MULTI"):
                req = set(row["required_skills"])
                r_cur = len(req & set(row["output"]["top8"])) / len(req)
                r_prev = len(req & set(prev["output"]["top8"])) / len(req)
                if r_cur > r_prev + 1e-12:
                    improved_req += 1
                elif r_cur < r_prev - 1e-12:
                    regressed_req += 1
                else:
                    unchanged_req += 1
            elif cat in ("NEGATIVE_CONTROL", "CAPABILITY_GAP"):
                entry = by_cat.setdefault(cat, {"added_false_act": 0, "removed_false_act": 0})
                if (not prev["activation"]) and row["activation"]:
                    entry["added_false_act"] += 1
                elif prev["activation"] and (not row["activation"]):
                    entry["removed_false_act"] += 1
        deltas = {
            "required_improved": improved_req,
            "required_regressed": regressed_req,
            "required_unchanged": unchanged_req,
            "safety_shifts": by_cat,
        }

    # Canonical 8,000-invocation Dev latency benchmark
    lat = run_latency_benchmark(
        router_factory=factory,
        prompts=latency_prompts_80,
        repetitions=100,
        warmup_passes=1,
        strict_p95_limit_ms=50.0,
    )
    gate_check = check_mandatory_gates(agg, p95_ms=lat["nearest_rank_ms"]["p95"], strict_lt_50=True)

    return {
        "config_id": config_id,
        "router_kwargs": {k: (str(v) if isinstance(v, Fraction) else v) for k, v in router_kwargs.items()},
        "aggregate": agg,
        "constituents": constituents,
        "latency": lat,
        "gate_check": gate_check,
        "diagnostics_summary": {
            "total_gate_active": total_gate_active,
            "decomp_counts": decomp_counts,
            "expanded_gate_shifts": exp_gate_shifts,
            "starvation_prompts": starvation_prompts,
            "starvation_skills_total": starvation_skills_total,
            "secondary_retained_prompts": secondary_retained_prompts,
            "gsd_intent_open_prompts": gsd_intent_open_prompts,
            "gsd_intent_top8_gsd_slots": gsd_intent_top8_gsd_slots,
            "gsd_intent_top8_gen_slots": gsd_intent_top8_gen_slots,
            "rule_injected_in_top8": rule_injected_in_top8,
        },
        "paired_deltas_vs_e0": deltas,
        "telemetry_path": f"commandment_phase2/router_v5/experiments_auth06/telemetry_{config_id}.jsonl",
        "per_prompt_rows": telemetry_rows,
    }


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    dev_pool, latency_prompts_80, dataset_hashes = load_verified_dev_pool()
    print(f"Loaded verified Historical Dev Pool: N={len(dev_pool)}, latency_prompts={len(latency_prompts_80)}")

    # E-0: Exact Router v4 parity check across ALL 370 prompts + baseline run
    v4 = TheCommandmentRouterV4()
    v5_e0_check = TheCommandmentRouterV5()
    parity_mismatches = []
    for item in dev_pool:
        r4 = v4.route(item["prompt"])
        r5 = v5_e0_check.route(item["prompt"])
        if r4 != r5:
            parity_mismatches.append({"prompt_id": item["prompt_id"], "v4": r4, "v5": r5})
    assert not parity_mismatches, f"E-0 PARITY FAILURE: {parity_mismatches[:3]}"
    print("E-0 PARITY VERIFIED: 370/370 exact match with TheCommandmentRouterV4 (0 mismatches).")

    all_results = {}

    # E-0 Baseline
    e0_res = evaluate_config(
        "E0_baseline",
        {"use_enriched_meta": False, "use_synonyms": False, "use_decomposition": False, "use_hierarchy": False},
        dev_pool, latency_prompts_80, e0_per_prompt=None,
    )
    e0_per_prompt = {r["prompt_id"]: r for r in e0_res.pop("per_prompt_rows")}
    all_results["E0_baseline"] = e0_res

    # E-1 Metadata Enrichment
    e1_res = evaluate_config(
        "E1_metadata",
        {"use_enriched_meta": True, "use_synonyms": False, "use_decomposition": False, "use_hierarchy": False},
        dev_pool, latency_prompts_80, e0_per_prompt,
    )
    e1_res.pop("per_prompt_rows")
    all_results["E1_metadata"] = e1_res

    # E-2 Synonyms (raw Q0 operational gate)
    e2_res = evaluate_config(
        "E2_synonyms",
        {"use_enriched_meta": False, "use_synonyms": True, "use_decomposition": False, "use_hierarchy": False, "expanded_gate": False},
        dev_pool, latency_prompts_80, e0_per_prompt,
    )
    e2_res.pop("per_prompt_rows")
    all_results["E2_synonyms"] = e2_res

    # E-3 Multi-Aspect Decomposition + NMARRF across {0.5, 0.8, 1.0}
    for w in (0.5, 0.8, 1.0):
        cid = f"E3_nmarrf_w_{str(w).replace('.', '_')}"
        r = evaluate_config(
            cid,
            {"use_enriched_meta": False, "use_synonyms": False, "use_decomposition": True, "use_hierarchy": False, "sub_aspect_weight": w},
            dev_pool, latency_prompts_80, e0_per_prompt,
        )
        r.pop("per_prompt_rows")
        all_results[cid] = r

    # E-4 Hierarchical 68/27 GSD (w_gsd = w_gen = 1.0)
    e4_res = evaluate_config(
        "E4_hierarchy",
        {"use_enriched_meta": False, "use_synonyms": False, "use_decomposition": False, "use_hierarchy": True},
        dev_pool, latency_prompts_80, e0_per_prompt,
    )
    e4_res.pop("per_prompt_rows")
    all_results["E4_hierarchy"] = e4_res

    # Eligibility Evaluation (Tier-1 Spec §10.1)
    def flat_summary(res_obj, extra=None):
        m = res_obj["aggregate"]["mandatory_metrics"]
        s = res_obj["aggregate"]["supplementary_metrics"]
        c = res_obj["aggregate"]["counts"]
        st = res_obj["aggregate"]["stage_candidate_recall"]
        d = {
            "config_id": res_obj["config_id"],
            "status": res_obj["aggregate"]["status"],
            "macro_recall": m["macro_recall_at_8"],
            "single_macro_recall": s["single_macro_recall_at_8"],
            "multi_macro_recall": s["multi_macro_recall_at_8"],
            "cmsr": s["cmsr_at_8"],
            "non_gsd_macro": s["non_gsd_macro_recall_at_8"],
            "gsd_macro": s["gsd_macro_recall_at_8"],
            "negative_fpr": m["negative_fpr"],
            "cap_gap_injections": c["cap_gap_injections"],
            "stage1_meta_top10": st["1_meta_top10"],
            "stage3_union": st["3_raw_union"],
            "p95_ms": res_obj["latency"]["nearest_rank_ms"]["p95"],
            "router_kwargs": res_obj["router_kwargs"],
        }
        if extra:
            d.update(extra)
        return d

    e0_f = flat_summary(e0_res)
    eligibility = {}

    e1_f = flat_summary(e1_res)
    eligibility["E-1"] = {
        "eligible": (e1_f["status"] == "VALID" and e1_f["cap_gap_injections"] == 0 and e1_f["negative_fpr"] <= 0.10
                     and e1_f["macro_recall"] >= e0_f["macro_recall"] and e1_f["stage1_meta_top10"] > e0_f["stage1_meta_top10"]),
        "summary": e1_f,
    }

    e2_f = flat_summary(e2_res)
    # LexCR(expanded): stage1_meta_top10 or stage3_union gains under expanded query tokens
    eligibility["E-2"] = {
        "eligible": (e2_f["status"] == "VALID" and e2_f["cap_gap_injections"] == 0 and e2_f["negative_fpr"] <= 0.10
                     and e2_f["macro_recall"] >= e0_f["macro_recall"]
                     and (e2_f["stage1_meta_top10"] > e0_f["stage1_meta_top10"] or e2_f["stage3_union"] > e0_f["stage3_union"])),
        "summary": e2_f,
    }

    e3_cands = []
    for w in (0.5, 0.8, 1.0):
        cid = f"E3_nmarrf_w_{str(w).replace('.', '_')}"
        ef = flat_summary(all_results[cid], {"w_j": w})
        ok = (ef["status"] == "VALID" and ef["cap_gap_injections"] == 0 and ef["negative_fpr"] <= 0.10
              and ef["macro_recall"] >= e0_f["macro_recall"] and ef["multi_macro_recall"] > e0_f["multi_macro_recall"])
        e3_cands.append((ok, ef))
    e3_elig_list = [ef for ok, ef in e3_cands if ok]
    e3_winner = None
    if e3_elig_list:
        e3_elig_list.sort(key=lambda c: (-c["macro_recall"], c["negative_fpr"], -c["cmsr"], c["w_j"], c["config_id"]))
        e3_winner = e3_elig_list[0]
    eligibility["E-3"] = {
        "eligible": e3_winner is not None,
        "candidates": [{"eligible": ok, **ef} for ok, ef in e3_cands],
        "winner": e3_winner,
    }

    e4_f = flat_summary(e4_res)
    e4_target_ok = (e4_f["non_gsd_macro"] > e0_f["non_gsd_macro"]) or (
        e4_f["gsd_macro"] > e0_f["gsd_macro"] and e4_f["non_gsd_macro"] >= e0_f["non_gsd_macro"]
    )
    eligibility["E-4"] = {
        "eligible": (e4_f["status"] == "VALID" and e4_f["cap_gap_injections"] == 0 and e4_f["negative_fpr"] <= 0.10
                     and e4_f["macro_recall"] >= e0_f["macro_recall"] and e4_target_ok),
        "summary": e4_f,
    }

    # E-5 Incremental Composition (fixed order E-1 -> E-2 -> E-3 -> E-4 across eligible interventions only)
    eligible_singles = {}
    ordered_additions = []
    if eligibility["E-1"]["eligible"]:
        eligible_singles["E-1"] = e1_f
        ordered_additions.append(("E-1", {"use_enriched_meta": True}))
    if eligibility["E-2"]["eligible"]:
        eligible_singles["E-2"] = e2_f
        ordered_additions.append(("E-2", {"use_synonyms": True, "expanded_gate": False}))
    if eligibility["E-3"]["eligible"]:
        eligible_singles["E-3"] = e3_winner
        ordered_additions.append(("E-3", {"use_decomposition": True, "sub_aspect_weight": e3_winner["w_j"]}))
    if eligibility["E-4"]["eligible"]:
        eligible_singles["E-4"] = e4_f
        ordered_additions.append(("E-4", {"use_hierarchy": True}))

    incremental_step_summaries = []
    cur_kwargs = {"use_enriched_meta": False, "use_synonyms": False, "use_decomposition": False, "use_hierarchy": False}
    prev_macro = e0_f["macro_recall"]
    accepted_labels = []
    e5_step_records = []

    for label, patch in ordered_additions:
        trial_kwargs = {**cur_kwargs, **patch}
        step_name = "E5_step_" + "_plus_".join(accepted_labels + [label])
        step_res = evaluate_config(step_name, trial_kwargs, dev_pool, latency_prompts_80, e0_per_prompt)
        step_res.pop("per_prompt_rows")
        all_results[step_name] = step_res
        sf = flat_summary(step_res)
        incremental_step_summaries.append(sf)

        step_ok = (sf["status"] == "VALID" and sf["cap_gap_injections"] == 0 and sf["negative_fpr"] <= 0.10 and sf["macro_recall"] >= prev_macro)
        e5_step_records.append({"step": label, "config_id": step_name, "action": "ACCEPT" if step_ok else "ROLLBACK", "summary": sf})
        if step_ok:
            cur_kwargs = trial_kwargs
            prev_macro = sf["macro_recall"]
            accepted_labels.append(label)

    # Best-single vs accepted composite verification using select_e5_composite
    accepted_only_steps = [r["summary"] for r in e5_step_records if r["action"] == "ACCEPT"]
    e5_decision = select_e5_composite(e0_f, eligible_singles, incremental_step_summaries)
    # Reconstruct winning E-5 kwargs cleanly from selected_id
    if e5_decision["selected_id"] == "E-0":
        e5_winner_kwargs = {"use_enriched_meta": False, "use_synonyms": False, "use_decomposition": False, "use_hierarchy": False}
    elif e5_decision["selected_id"] in eligible_singles:
        # Rollback to best single
        raw_kw = eligible_singles[e5_decision["selected_id"]]["router_kwargs"]
        e5_winner_kwargs = {
            "use_enriched_meta": raw_kw.get("use_enriched_meta", False),
            "use_synonyms": raw_kw.get("use_synonyms", False),
            "use_decomposition": raw_kw.get("use_decomposition", False),
            "use_hierarchy": raw_kw.get("use_hierarchy", False),
            "sub_aspect_weight": float(Fraction(raw_kw.get("sub_aspect_weight", "0.8"))),
        }
    else:
        e5_winner_kwargs = cur_kwargs

    # E-6 Bounded 6-config scalar grid on winning E-5 architecture
    e6_summaries = []
    for tau_m in (9.0, 8.0, 7.5):
        for full_c in (12.0, 8.0):
            cid = f"E6_tau_{str(tau_m).replace('.', '_')}_full_{str(full_c).replace('.', '_')}"
            kw = {**e5_winner_kwargs, "tau_meta": tau_m, "consensus_meta_min": 6.0, "full_consensus_min": full_c}
            r = evaluate_config(cid, kw, dev_pool, latency_prompts_80, e0_per_prompt)
            r.pop("per_prompt_rows")
            all_results[cid] = r
            ef = flat_summary(r, {"tau_meta": tau_m, "full_consensus_min": full_c, "is_unchanged_v4_thresholds": (tau_m == 9.0 and full_c == 12.0)})
            e6_summaries.append(ef)

    e6_decision = select_e6_candidate(e6_summaries, strict_lt_50=True)

    summary_payload = {
        "auth_basis": "AUTH-06 (Decision Log v59, Manifest v61)",
        "dataset_hashes": dataset_hashes,
        "e0_parity_mismatches": 0,
        "eligibility": eligibility,
        "e5_steps": e5_step_records,
        "e5_decision": e5_decision,
        "e5_winner_kwargs": e5_winner_kwargs,
        "e6_candidates": e6_summaries,
        "e6_decision": e6_decision,
        "results": all_results,
    }

    out_json = os.path.join(OUT_DIR, "router_v5_auth06_experiment_results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary_payload, f, indent=2)

    print("\n=== AUTH-06 EXPERIMENT SUMMARY ===")
    for cid, robj in all_results.items():
        m = robj["aggregate"]["mandatory_metrics"]
        s = robj["aggregate"]["supplementary_metrics"]
        c = robj["aggregate"]["counts"]
        l = robj["latency"]["nearest_rank_ms"]["p95"]
        print(f"  {cid:30s} | Macro={m['macro_recall_at_8']*100:6.2f}% | S={s['single_macro_recall_at_8']*100:6.2f}% | M={s['multi_macro_recall_at_8']*100:6.2f}% | FPR={c['negative_activations']}/{c['negative']} ({m['negative_fpr']*100:5.2f}%) | Gap={c['cap_gap_injections']}/{c['cap_gap']} | P95={l:6.3f}ms")
    print("Eligibility:", {k: v["eligible"] for k, v in eligibility.items()})
    print("E-5 decision:", e5_decision["selected_id"], e5_decision["mode"])
    print("E-6 decision:", e6_decision["status"], e6_decision["action"], (e6_decision["selected"]["config_id"] if e6_decision["selected"] else None))


if __name__ == "__main__":
    main()
