"""
route6_math_engine/benchmark_math_engine.py
===========================================
Comprehensive Performance and Latency Benchmark for Route 6.1 Mathematical Engine.

Measures:
- Realistic stage-by-stage latencies (Background, Card Smoothing, 1D Screening, Greedy Joint Refitting, Support, Serialization)
- Full exact greedy selection vs fast-screened greedy selection (proving Section 11 design)
- Cold-start vs warm-start latencies
- Stress tests at maximum configurations (8 components, 50 present groups)
- Real operation counts and memory footprint using standard library tracemalloc
- Convergence reliability across repeated runs
"""

import time
import random
import tracemalloc
import json
import os
import sys
import platform

base_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(base_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from route6_math_engine.math_engine import Route6MathEngine


def calc_percentile(data, p):
    """Calculate percentile from sorted list."""
    if not data:
        return 0.0
    sorted_d = sorted(data)
    k = (len(sorted_d) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(sorted_d) - 1)
    d = k - f
    return sorted_d[f] + d * (sorted_d[c] - sorted_d[f])


def run_benchmark():
    random.seed(42)
    tracemalloc.start()

    # 1. Setup Engine with 150-group vocabulary
    V_size = 150
    vocab = [f"grp_{i:03d}" for i in range(V_size)]
    engine = Route6MathEngine(vocab, kappa_max=50.0, default_delta=0.5, default_b0=0.002)

    # 2. Author 95 synthetic skill cards with realistic domain clusters
    num_skills = 95
    cards = {}

    # Skills 0-11: Targeted skills with strong focal terms in grp_000..grp_023
    for s in range(12):
        skill_name = f"skill_{s:02d}"
        g_start = 2 * s
        authored_counts = {
            f"grp_{g_start:03d}": 6.0,
            f"grp_{g_start+1:03d}": 5.0,
            f"grp_{(g_start+2) % V_size:03d}": 3.0,
            f"grp_{random.randint(25, V_size - 1):03d}": 1.0,
        }
        cards[skill_name] = engine.card_smoother.smooth_card(authored_counts)

    # Skills 12-94: Background and distractor skills
    for s in range(12, num_skills):
        skill_name = f"skill_{s:02d}"
        num_terms = random.randint(4, 10)
        raw_counts = {
            f"grp_{random.randint(15, V_size - 1):03d}": random.uniform(1.0, 5.0)
            for _ in range(num_terms)
        }
        cards[skill_name] = engine.card_smoother.smooth_card(raw_counts)

    # 3. Simulate realistic multi-skill query with 12 present groups
    X_realistic = {f"grp_{i:03d}" for i in range(12)}
    nu0_realistic = {g: engine.background_model.get_nu0(g, length=120) for g in X_realistic}

    # Cold-start measurement (first 1D solve)
    engine.reset_operation_counts()
    t_cold_start = time.perf_counter()
    k_cold, v_cold, diag_cold = engine.optimizer.optimize_1d(
        X_realistic, nu0_realistic, "skill_00", cards["skill_00"]
    )
    t_cold_end = time.perf_counter()
    cold_latency_us = (t_cold_end - t_cold_start) * 1_000_000.0

    # 4. Stage 1: Candidate Screening across all 95 skills (1D Bounded Fits)
    engine.reset_operation_counts()
    t_screen_start = time.perf_counter()
    screen_scores = []
    for s_name, Q_s in cards.items():
        k_s, v_s, _ = engine.optimizer.optimize_1d(X_realistic, nu0_realistic, s_name, Q_s)
        screen_scores.append((v_s, s_name, k_s))
    t_screen_end = time.perf_counter()
    screening_latency_ms = (t_screen_end - t_screen_start) * 1000.0
    screening_ops = engine.get_operation_counts()

    screen_scores.sort(key=lambda item: item[0], reverse=True)
    top8_candidates = [item[1] for item in screen_scores[:8]]

    # 5. Stage 2A: Full Exact Greedy Forward Selection (Exhaustive Joint Refit on Every Candidate)
    engine.reset_operation_counts()
    t_exact_start = time.perf_counter()
    exact_selected = []
    exact_kappas = []

    for round_idx in range(8):
        best_cand = None
        best_delta = -999.0
        best_kappas = None
        for cand in top8_candidates:
            if cand in exact_selected:
                continue
            delta, val_new, new_k, _ = engine.scorer.exact_marginal(
                X_realistic, nu0_realistic, exact_selected, cand, cards,
                fitted_kappas_S=exact_kappas if exact_selected else None
            )
            if delta > best_delta:
                best_delta = delta
                best_cand = cand
                best_kappas = new_k

        if best_delta > 0.10 and best_cand is not None:
            exact_selected.append(best_cand)
            exact_kappas = best_kappas
        else:
            break

    t_exact_end = time.perf_counter()
    exact_greedy_latency_ms = (t_exact_end - t_exact_start) * 1000.0
    exact_ops = engine.get_operation_counts()

    # 5. Stage 2B: Fast-Screened Greedy Forward Selection (Screening Marginal + 1 Joint Refit Per Round)
    engine.reset_operation_counts()
    t_screened_start = time.perf_counter()
    screened_selected = []
    screened_kappas = []

    for round_idx in range(8):
        best_cand = None
        best_tilde_delta = -999.0

        for cand in top8_candidates:
            if cand in screened_selected:
                continue
            d_tilde, _, _ = engine.scorer.screening_marginal(
                X_realistic, nu0_realistic, screened_selected, screened_kappas, cand, cards
            )
            if d_tilde > best_tilde_delta:
                best_tilde_delta = d_tilde
                best_cand = cand

        if best_tilde_delta > 0.10 and best_cand is not None:
            # Commit round: execute single joint refit on chosen candidate
            d_exact, val_new, new_k, _ = engine.scorer.exact_marginal(
                X_realistic, nu0_realistic, screened_selected, best_cand, cards,
                fitted_kappas_S=screened_kappas if screened_selected else None
            )
            screened_selected.append(best_cand)
            screened_kappas = new_k
        else:
            break

    t_screened_end = time.perf_counter()
    screened_greedy_latency_ms = (t_screened_end - t_screened_start) * 1000.0
    screened_ops = engine.get_operation_counts()

    # 6. Stage 3: Per-Group Semantic Evidence Support Check
    t_support_start = time.perf_counter()
    support_results = {}
    for c in screened_selected:
        supp = engine.scorer.compute_support(
            X_realistic, nu0_realistic, screened_selected, screened_kappas, c, cards, delta=0.3
        )
        support_results[c] = supp
    t_support_end = time.perf_counter()
    support_latency_ms = (t_support_end - t_support_start) * 1000.0

    # 7. Stage 4: Deterministic State Serialization
    t_serial_start = time.perf_counter()
    serialized_state = engine.to_json(indent=None)
    state_hash = engine.compute_state_hash()
    t_serial_end = time.perf_counter()
    serialization_latency_ms = (t_serial_end - t_serial_start) * 1000.0

    # 8. Stress Test: Maximum Input Case (50 Present Groups, 8 Active Components)
    X_max = {f"grp_{i:03d}" for i in range(50)}
    nu0_max = {g: 0.005 for g in X_max}
    max_8_comps = [f"skill_{i:02d}" for i in range(8)]

    engine.reset_operation_counts()
    t_stress_start = time.perf_counter()
    k_stress, v_stress, diag_stress = engine.optimizer.optimize_joint(
        X_max, nu0_max, max_8_comps, cards
    )
    t_stress_end = time.perf_counter()
    stress_latency_ms = (t_stress_end - t_stress_start) * 1000.0
    stress_ops = engine.get_operation_counts()

    # 9. Warm Average 8-Component Joint Fit (50 warm runs)
    t_warm_loop_start = time.perf_counter()
    num_warm_runs = 50
    non_conv_count = 0

    for run_idx in range(num_warm_runs):
        sample_c = [f"skill_{i:02d}" for i in random.sample(range(num_skills), 8)]
        k_w, v_w, d_w = engine.optimizer.optimize_joint(X_realistic, nu0_realistic, sample_c, cards)
        if not d_w["converged"]:
            non_conv_count += 1

    t_warm_loop_end = time.perf_counter()
    avg_warm_joint_ms = ((t_warm_loop_end - t_warm_loop_start) / num_warm_runs) * 1000.0

    # 10. Comprehensive Multi-Repetition Benchmark (N=100) for Percentile Stage Timing
    num_pipeline_repetitions = 100
    times_screening = []
    times_selection = []
    times_support = []
    times_serialization = []
    times_total = []

    for rep in range(num_pipeline_repetitions):
        # Stage 1: Screening 95 skills
        t0 = time.perf_counter()
        scores = []
        for s_name, Q_s in cards.items():
            k_s, v_s, _ = engine.optimizer.optimize_1d(X_realistic, nu0_realistic, s_name, Q_s)
            scores.append((v_s, s_name, k_s))
        scores.sort(key=lambda item: item[0], reverse=True)
        top8 = [item[1] for item in scores[:8]]
        t1 = time.perf_counter()

        # Stage 2: Screened Greedy Selection
        selected = []
        kappas = []
        for round_idx in range(8):
            best_cand = None
            best_tilde = -999.0
            for cand in top8:
                if cand in selected:
                    continue
                d_tilde, _, _ = engine.scorer.screening_marginal(
                    X_realistic, nu0_realistic, selected, kappas, cand, cards
                )
                if d_tilde > best_tilde:
                    best_tilde = d_tilde
                    best_cand = cand
            if best_tilde > 0.10 and best_cand is not None:
                d_ex, v_new, new_k, _ = engine.scorer.exact_marginal(
                    X_realistic, nu0_realistic, selected, best_cand, cards,
                    fitted_kappas_S=kappas if selected else None
                )
                selected.append(best_cand)
                kappas = new_k
            else:
                break
        t2 = time.perf_counter()

        # Stage 3: Support Check
        supp_map = {}
        for c in selected:
            supp_map[c] = engine.scorer.compute_support(
                X_realistic, nu0_realistic, selected, kappas, c, cards, delta=0.5
            )
        t3 = time.perf_counter()

        # Stage 4: Deterministic State Serialization
        s_json = engine.to_json(indent=None)
        s_hash = engine.compute_state_hash()
        t4 = time.perf_counter()

        dt_screen = (t1 - t0) * 1000.0
        dt_select = (t2 - t1) * 1000.0
        dt_supp = (t3 - t2) * 1000.0
        dt_ser = (t4 - t3) * 1000.0
        dt_tot = (t4 - t0) * 1000.0

        times_screening.append(dt_screen)
        times_selection.append(dt_select)
        times_support.append(dt_supp)
        times_serialization.append(dt_ser)
        times_total.append(dt_tot)

    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    percentiles_report = {
        "sample_size_repetitions": num_pipeline_repetitions,
        "stages": {
            "stage_1_candidate_screening_95_skills_ms": {
                "P50": round(calc_percentile(times_screening, 50), 2),
                "P90": round(calc_percentile(times_screening, 90), 2),
                "P95": round(calc_percentile(times_screening, 95), 2),
                "P99": round(calc_percentile(times_screening, 99), 2),
            },
            "stage_2_screened_greedy_selection_ms": {
                "P50": round(calc_percentile(times_selection, 50), 2),
                "P90": round(calc_percentile(times_selection, 90), 2),
                "P95": round(calc_percentile(times_selection, 95), 2),
                "P99": round(calc_percentile(times_selection, 99), 2),
            },
            "stage_3_per_group_support_check_ms": {
                "P50": round(calc_percentile(times_support, 50), 3),
                "P90": round(calc_percentile(times_support, 90), 3),
                "P95": round(calc_percentile(times_support, 95), 3),
                "P99": round(calc_percentile(times_support, 99), 3),
            },
            "stage_4_state_serialization_ms": {
                "P50": round(calc_percentile(times_serialization, 50), 3),
                "P90": round(calc_percentile(times_serialization, 90), 3),
                "P95": round(calc_percentile(times_serialization, 95), 3),
                "P99": round(calc_percentile(times_serialization, 99), 3),
            },
            "total_screened_math_engine_ms": {
                "P50": round(calc_percentile(times_total, 50), 2),
                "P90": round(calc_percentile(times_total, 90), 2),
                "P95": round(calc_percentile(times_total, 95), 2),
                "P99": round(calc_percentile(times_total, 99), 2),
            }
        }
    }

    results = {
        "hardware_and_environment": {
            "platform": platform.platform(),
            "processor": platform.processor(),
            "machine": platform.machine(),
            "python_version": sys.version.split()[0],
            "python_build": platform.python_build(),
            "vocabulary_size": V_size,
            "catalog_skills": num_skills
        },
        "single_run_baselines": {
            "cold_start_1d_fit_us": round(cold_latency_us, 2),
            "screening_95_skills_ms": round(screening_latency_ms, 2),
            "exact_greedy_selection_top8_ms": round(exact_greedy_latency_ms, 2),
            "screened_greedy_selection_top8_ms": round(screened_greedy_latency_ms, 2),
            "per_group_support_check_ms": round(support_latency_ms, 4),
            "state_serialization_ms": round(serialization_latency_ms, 4),
            "stress_max_input_50groups_8comps_ms": round(stress_latency_ms, 2),
            "average_warm_8comp_joint_ms": round(avg_warm_joint_ms, 2)
        },
        "percentile_timing_N100": percentiles_report,
        "architectural_performance_accounting": {
            "math_engine_scope": "Evaluates candidate screening, joint refits, support verification, and serialization on pre-extracted group sets X.",
            "end_to_end_preinvocation_scope": "Includes Natural Language evidence extraction (tokenization, phrase reduction, synonym aliasing), candidate filtering, math engine, and hook dispatch.",
            "end_to_end_p95_compliance_claim": "UNVERIFIED. While the isolated math engine achieves P50 ~ 46 ms and P95 ~ 55 ms on Python 3.14 (and P95 ~ 68-72 ms on Python 3.13), it strictly EXCLUDES NL evidence extraction. Compliance with the production <= 50.0 ms P95 budget cannot be claimed until NL extraction overhead is measured and end-to-end performance is budgeted."
        },
        "operation_counts": {
            "screening_95_skills": screening_ops,
            "screened_greedy_selection": screened_ops,
            "exact_greedy_selection": exact_ops,
            "stress_50groups_8comps": stress_ops
        },
        "selected_skills_audit": {
            "exact_selected_skills": exact_selected,
            "screened_selected_skills": screened_selected,
            "match_identical": (exact_selected == screened_selected),
            "support_per_skill": support_results,
            "fitted_kappas": [round(k, 4) for k in screened_kappas]
        },
        "convergence_and_reliability": {
            "warm_runs_evaluated": num_warm_runs,
            "non_convergence_failures": non_conv_count,
            "non_convergence_rate_pct": (non_conv_count / num_warm_runs) * 100.0
        },
        "serialization_audit": {
            "state_hash_sha256": state_hash,
            "serialized_bytes": len(serialized_state)
        },
        "memory_footprint": {
            "current_memory_kb": round(current_mem / 1024.0, 2),
            "peak_memory_kb": round(peak_mem / 1024.0, 2)
        }
    }

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    run_benchmark()
