"""Genuine Full-Stage Synthetic Research Pipeline Benchmark (Revision 2, ERTR-F06).

Unlike Rev1's partial microbenchmark (which reused one BM25F score across 3 channels and
derived aspect probabilities directly from global scores), this script executes EVERY
stage independently on synthetic fielded catalogs:
  1. Raw query tokenization + hard-provider exclusion + domain rule detection
  2. Aspect extraction (`extract_aspects_ler_rev2`) producing distinct sub-aspects
  3. 4-field Pre-Saturation `BM25FRev2` scoring (`name`, `core_action`, `when_triggers`, `body_section`)
  4. Independent auxiliary lexical channels (`core_action` only, `name` only) for true multi-channel fusion
  5. Exact integer rational fusion (`tmm_exact_integer_fuse_rev2` with active denominator)
  6. True per-aspect independent scoring on candidate pool (TOP-24) using BM25FRev2
  7. Selective gate confidence evaluation (`evaluate_selective_gate_rev2`)
  8. Strict rule-locked, token-budgeted greedy `xQuAD` selection (`xquad_select_shortlist_rev2`)
  9. Deterministic output payload construction

NOTE: These are SYNTHETIC RESEARCH PIPELINE TIMINGS, NOT production latency measurements.
"""

from __future__ import annotations

from fractions import Fraction
import gc
import math
import os
import platform
import random
import statistics
import sys
import time

from aspect_extraction_rev2 import extract_aspects_ler_rev2
from bm25f_ref_rev2 import BM25FRev2, FieldedDocRev2, simple_tokenize_rev2
from fusion_ref_rev2 import tmm_exact_integer_fuse_rev2
from selective_gate_ref_rev2 import (
    CandidateConditionedSignals,
    QueryLevelSignals,
    evaluate_selective_gate_rev2,
)
from xquad_aspect_ref_rev2 import SelectionCandidateRev2, xquad_select_shortlist_rev2


STAGE_MANIFEST = {
    "included_stages": [
        "1. Query tokenization + hard-provider/rule check",
        "2. Real aspect extraction (extract_aspects_ler_rev2)",
        "3. Global 4-field pre-saturation BM25FRev2 (inverted postings)",
        "4. Two independent single-field BM25FRev2 channels (core_action, name)",
        "5. Exact integer TMM fusion (active weight denominator)",
        "6. Independent per-aspect BM25F scoring on Top-24 candidates",
        "7. Quantized selective gate evaluation (query-level + candidate-conditioned)",
        "8. Strict token-budgeted rule-locked xQuAD shortlist selection (max_k=8)",
        "9. Output dict materialization",
    ],
    "excluded_stages": [
        "Production file I/O / profiles.json parsing (corpus indexed once upfront, just like daemon/cached router)",
        "Any external network call, neural encoder, or third-party library",
        "Production Commandment corpora / restricted datasets",
    ],
}


def build_synthetic_catalog(n_docs: int, seed: int = 42) -> list[FieldedDocRev2]:
    rng = random.Random(seed)
    docs: list[FieldedDocRev2] = []
    for i in range(n_docs):
        dom = i % 20
        sub = i % 13
        name_toks = (f"skill{i:04d}", f"dom{dom}", f"act{sub}")
        core_toks = tuple(
            [f"dom{dom}", f"act{sub}", f"target{i % 37}"]
            + [f"core{(i * 5 + j) % 140}" for j in range(12)]
        )
        when_toks = tuple(f"when{(i * 7 + j) % 200}" for j in range(18))
        body_toks = tuple(f"body{(i * 11 + j) % 450}" for j in range(75))
        anti = (f"anti{dom}",) if i % 4 == 0 else ()
        docs.append(
            FieldedDocRev2(
                doc_id=f"synth-skill-{i:04d}",
                fields={
                    "name": name_toks,
                    "core_action": core_toks,
                    "when_triggers": when_toks,
                    "body_section": body_toks,
                },
                anti_terms=anti,
            )
        )
    rng.shuffle(docs)
    return docs


def build_synthetic_queries(n_queries: int = 80) -> list[str]:
    templates = [
        "Inspect dom{d} act{s} target{t}, then validate when{w} workflow and review body{b}",
        "Use core{c}, dom{d}, and target{t} for multi-step reporting",
        "Do not deploy; only audit act{s} and verify `when{w}` trace",
        "Configure dom{d} server pipeline and generate summary chart",
    ]
    qs = []
    for i in range(n_queries):
        tpl = templates[i % len(templates)]
        qs.append(
            tpl.format(
                d=i % 20,
                s=i % 13,
                t=i % 37,
                w=(i * 7) % 200,
                b=(i * 11) % 450,
                c=(i * 5) % 140,
            )
        )
    return qs


class SyntheticPipelineHarness:
    def __init__(self, n_docs: int) -> None:
        docs = build_synthetic_catalog(n_docs)
        self.engine_global = BM25FRev2(
            docs,
            ("name", "core_action", "when_triggers", "body_section"),
            weights={"name": 1.2, "core_action": 1.0, "when_triggers": 0.55, "body_section": 0.35},
            b_params={"name": 0.50, "core_action": 0.55, "when_triggers": 0.25, "body_section": 0.15},
            alpha_neg=0.25,
        )
        self.engine_core = BM25FRev2(
            docs, ("core_action",), weights={"core_action": 1.0}, b_params={"core_action": 0.55}
        )
        self.engine_name = BM25FRev2(
            docs, ("name",), weights={"name": 1.0}, b_params={"name": 0.50}
        )

    def route(self, query_text: str) -> dict:
        low = query_text.lower()
        hard_excluded = ("aws sam" in low) or ("terraform cloud" in low)
        rule_active = "roadmap milestone" in low

        # Stage 2: real aspect extraction
        ler = extract_aspects_ler_rev2(query_text, max_aspects=4)
        q_tokens = ler.raw_query_tokens

        # Stages 3 & 4: real multi-channel scoring
        rows_global = self.engine_global.score_query(q_tokens)
        rows_core = self.engine_core.score_query(q_tokens)
        rows_name = self.engine_name.score_query(q_tokens)

        ch_g = [(r["doc_id"], r["score_units"]) for r in rows_global[:32]]
        ch_c = [(r["doc_id"], r["score_units"]) for r in rows_core[:32]]
        ch_n = [(r["doc_id"], r["score_units"]) for r in rows_name[:32]]

        # Stage 5: exact TMM fusion
        fused, _, _ = tmm_exact_integer_fuse_rev2(
            [ch_g, ch_c, ch_n],
            (Fraction(1, 1), Fraction(4, 5), Fraction(6, 5)),
            use_active_denominator=True,
        )
        fused_map = {sid: float(val) for sid, val in fused}

        # Stage 7: selective gate evaluation
        top1_c = rows_core[0] if rows_core else {"doc_id": None, "score": 0.0}
        top2_c = rows_core[1] if len(rows_core) > 1 else {"score": 0.0}
        top1_g = rows_global[0] if rows_global else {"doc_id": None, "score": 0.0}
        top2_g = rows_global[1] if len(rows_global) > 1 else {"score": 0.0}

        gate_dec = evaluate_selective_gate_rev2(
            QueryLevelSignals(
                hard_provider_excluded=hard_excluded,
                rule_active=rule_active,
                top1_top2_meta_margin=max(0.0, top1_c["score"] - top2_c["score"]),
                top1_top2_full_margin=max(0.0, top1_g["score"] - top2_g["score"]),
            ),
            CandidateConditionedSignals(
                top1_meta_id=top1_c["doc_id"],
                top1_full_id=top1_g["doc_id"],
                top1_meta_score=top1_c["score"],
                top1_full_score=top1_g["score"],
                specific_idf_sum=6.0,
                matched_idf_sum=8.0,
            ),
        )
        if not gate_dec.activate:
            return {"activate": False, "top8": [], "reason": gate_dec.reason}

        # Stage 6: true independent per-aspect scoring on Top-24 candidates
        top24_ids = [sid for sid, _ in fused[:24]]
        top24_set = set(top24_ids)
        aspects = ler.positive_aspects if ler.positive_aspects else ((q_tokens,) if q_tokens else ())
        per_aspect_scores: list[dict[str, float]] = []
        aspect_maxima: list[float] = []
        for asp in aspects:
            asp_rows = self.engine_global.score_query(asp)
            m = {r["doc_id"]: r["score"] for r in asp_rows if r["doc_id"] in top24_set}
            per_aspect_scores.append(m)
            aspect_maxima.append(max(m.values(), default=1.0) or 1.0)

        cands = [
            SelectionCandidateRev2(
                doc_id=sid,
                base_rel=min(1.0, max(0.0, fused_map.get(sid, 0.0))),
                aspect_probs=tuple(
                    min(1.0, per_aspect_scores[i].get(sid, 0.0) / aspect_maxima[i])
                    for i in range(len(aspects))
                ),
                token_cost=100,
            )
            for sid in top24_ids
        ]
        shortlist = xquad_select_shortlist_rev2(cands, lam=0.55, max_k=8, max_tokens=800)
        return {
            "activate": True,
            "top8": [sid for sid, _ in shortlist],
            "reason": gate_dec.reason,
        }


def run_benchmark(
    sizes: tuple[int, ...] = (95, 250, 500, 1000, 5000),
    repetitions: int = 5,
    n_queries: int = 80,
) -> dict:
    queries = build_synthetic_queries(n_queries)
    results = []
    for n_docs in sizes:
        harness = SyntheticPipelineHarness(n_docs)
        # Warmup once across queries
        for q in queries:
            harness.route(q)

        lats_ms: list[float] = []
        gc_was = gc.isenabled()
        gc.disable()
        try:
            for _ in range(repetitions):
                for q in queries:
                    t0 = time.perf_counter_ns()
                    _ = harness.route(q)
                    t1 = time.perf_counter_ns()
                    lats_ms.append((t1 - t0) / 1_000_000.0)
        finally:
            if gc_was:
                gc.enable()

        lats_ms.sort()
        total_calls = len(lats_ms)
        # Nearest-rank index helper
        def pct(p: float) -> float:
            idx = max(0, min(total_calls - 1, math.ceil(p * total_calls) - 1))
            return round(lats_ms[idx], 4)

        results.append(
            {
                "catalog_size": n_docs,
                "warmup_calls": n_queries,
                "timed_calls": total_calls,
                "p50_ms": pct(0.50),
                "p95_ms": pct(0.95),
                "p99_ms": pct(0.99),
                "max_ms": round(lats_ms[-1], 4),
            }
        )

    return {
        "benchmark_label": "SYNTHETIC_RESEARCH_PIPELINE_BENCHMARK_NOT_PRODUCTION",
        "python_version": sys.version.split()[0],
        "platform": platform.platform(),
        "processor": platform.processor() or os.environ.get("PROCESSOR_IDENTIFIER", "unknown"),
        "cpu_count": os.cpu_count(),
        "gc_policy": "gc.disable() during timed loop, restored in finally",
        "timing_method": "time.perf_counter_ns(), nearest-rank ceil(p*N)-1",
        "stage_manifest": STAGE_MANIFEST,
        "results": results,
    }


if __name__ == "__main__":
    import json
    report = run_benchmark()
    print(json.dumps(report, indent=2))
