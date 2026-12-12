"""Shared evidence matrix comparator framework (Revision 2, ERTR-F07).

Builds ONE shared quantitative evidence matrix per scenario from which ALL FOUR
comparators derive their exact inputs deterministically:
1. Existing Score-Aware TMM ranking (`tmm_exact_integer_fuse_rev2`)
2. Cumulative NMARRF across per-aspect rankings derived from `aspect_scores`
3. Balanced Greedy xQuAD (`lam=0.55`) derived from TMM base relevance & calibrated `aspect_probs`
4. Pure Deterministic Coverage Objective (`lam=0.9999`) derived from same probabilities
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Sequence

from fusion_ref_rev2 import tmm_exact_integer_fuse_rev2
from xquad_aspect_ref_rev2 import (
    SelectionCandidateRev2,
    coverage_objective_select_rev2,
    xquad_select_shortlist_rev2,
)


@dataclass(frozen=True)
class SharedDocEvidence:
    doc_id: str
    meta_units: int
    full_units: int
    name_units: int
    aspect_scores: tuple[int, ...]  # integer scores >= 0 on each query aspect
    token_cost: int = 100


@dataclass(frozen=True)
class SharedEvidenceScenario:
    name: str
    docs: tuple[SharedDocEvidence, ...]
    required_ids: frozenset[str]
    locked_ids: tuple[str, ...] = ()
    max_k: int = 3
    max_tokens: int | None = None
    channel_weights: tuple[Fraction, Fraction, Fraction] = (
        Fraction(1, 1),
        Fraction(4, 5),
        Fraction(6, 5),
    )
    aspect_ref_cap: int = 100_000


def run_shared_evidence_comparators(scn: SharedEvidenceScenario) -> dict[str, dict]:
    """Run all 4 comparators on identical inputs derived solely from `scn.docs`."""
    ch_meta = [(d.doc_id, d.meta_units) for d in scn.docs if d.meta_units > 0]
    ch_full = [(d.doc_id, d.full_units) for d in scn.docs if d.full_units > 0]
    ch_name = [(d.doc_id, d.name_units) for d in scn.docs if d.name_units > 0]

    # Sort each positive list canonically by (-units, doc_id) before feeding TMM (for primary_rank determinism)
    ch_meta.sort(key=lambda x: (-x[1], x[0]))
    ch_full.sort(key=lambda x: (-x[1], x[0]))
    ch_name.sort(key=lambda x: (-x[1], x[0]))

    tmm_ranked, _, _ = tmm_exact_integer_fuse_rev2(
        [ch_meta, ch_full, ch_name],
        scn.channel_weights,
        rule_ids=scn.locked_ids,
        use_active_denominator=True,
    )
    tmm_map = {sid: float(val) for sid, val in tmm_ranked}
    score_aware_top = [sid for sid, _ in tmm_ranked[: scn.max_k]]

    # 2. NMARRF derived strictly from scn.docs aspect_scores (+ mandatory rule priority)
    n_aspects = len(scn.docs[0].aspect_scores) if scn.docs else 0
    rule_set = set(scn.locked_ids)
    nmarrf_scores: dict[str, float] = {d.doc_id: 0.0 for d in scn.docs}
    for a_idx in range(n_aspects):
        ranked_a = sorted(
            ((d.doc_id, d.aspect_scores[a_idx]) for d in scn.docs if d.aspect_scores[a_idx] > 0),
            key=lambda x: (-x[1], x[0]),
        )
        for rk, (sid, _) in enumerate(ranked_a, 1):
            nmarrf_scores[sid] += (1.0 / n_aspects) / (60.0 + rk)
    nmarrf_order = sorted(
        (d.doc_id for d in scn.docs),
        key=lambda sid: (sid not in rule_set, -nmarrf_scores[sid], sid),
    )
    nmarrf_top = nmarrf_order[: scn.max_k]

    # 3 & 4. Shared SelectionCandidateRev2 pool derived deterministically from TMM + aspect_scores
    max_per_aspect = [
        max([d.aspect_scores[i] for d in scn.docs] + [scn.aspect_ref_cap])
        for i in range(n_aspects)
    ]
    cands = [
        SelectionCandidateRev2(
            doc_id=d.doc_id,
            base_rel=min(1.0, max(0.0, tmm_map.get(d.doc_id, 0.0))),
            aspect_probs=tuple(
                min(1.0, d.aspect_scores[i] / max_per_aspect[i])
                for i in range(n_aspects)
            ),
            token_cost=d.token_cost,
        )
        for d in scn.docs
    ]
    xquad_055_top = [
        sid
        for sid, _ in xquad_select_shortlist_rev2(
            cands,
            locked_ids=scn.locked_ids,
            lam=0.55,
            max_k=scn.max_k,
            max_tokens=scn.max_tokens,
        )
    ]
    xquad_075_top = [
        sid
        for sid, _ in xquad_select_shortlist_rev2(
            cands,
            locked_ids=scn.locked_ids,
            lam=0.75,
            max_k=scn.max_k,
            max_tokens=scn.max_tokens,
        )
    ]
    cov_top = [
        sid
        for sid, _ in coverage_objective_select_rev2(
            cands,
            locked_ids=scn.locked_ids,
            lam=0.9999,
            max_k=scn.max_k,
            max_tokens=scn.max_tokens,
        )
    ]

    def _metrics(top_ids: list[str]) -> dict:
        got = set(top_ids)
        req = scn.required_ids
        recall = len(got & req) / len(req) if req else 1.0
        return {"top": top_ids, "recall": round(recall, 4), "complete": req.issubset(got)}

    return {
        "score_aware": _metrics(score_aware_top),
        "nmarrf": _metrics(nmarrf_top),
        "xquad_055": _metrics(xquad_055_top),
        "xquad_075": _metrics(xquad_075_top),
        "coverage_objective": _metrics(cov_top),
    }


def build_adversarial_comparator_suite() -> list[SharedEvidenceScenario]:
    """Six balanced adversarial scenarios mapping BOTH win zones and failure boundaries."""
    # S1: Broad weak-aspect generalist G scores high globally (112k/122k/91k) and #2 on every
    # aspect list (28k each, insufficient to solve each task), crowding S3 out of NMARRF & Score-Aware.
    s1 = SharedEvidenceScenario(
        name="S1_three_specialists_vs_weak_aspect_generalist",
        docs=(
            SharedDocEvidence("S1", 110_000, 120_000, 90_000, (95_000,      0,      0)),
            SharedDocEvidence("S2", 105_000, 115_000, 88_000, (     0, 95_000,      0)),
            SharedDocEvidence("S3", 100_000, 110_000, 85_000, (     0,      0, 95_000)),
            SharedDocEvidence("G",  112_000, 122_000, 91_000, (28_000, 28_000, 28_000)),
            SharedDocEvidence("D1",  90_000,  95_000, 40_000, (29_000,      0,      0)),
        ),
        required_ids=frozenset({"S1", "S2", "S3"}),
        max_k=3,
    )

    # S2: Strong true multi-purpose skill G_true vs weak noisy single-aspect matches
    s2 = SharedEvidenceScenario(
        name="S2_strong_true_generalist_vs_weak_specialists",
        docs=(
            SharedDocEvidence("G_true", 180_000, 200_000, 150_000, (85_000, 85_000)),
            SharedDocEvidence("G_ally", 140_000, 160_000, 110_000, (70_000, 68_000)),
            SharedDocEvidence("W1",      20_000,  15_000,       0, (35_000,      0)),
            SharedDocEvidence("W2",      18_000,  12_000,       0, (     0, 34_000)),
        ),
        required_ids=frozenset({"G_true"}),
        max_k=1,
    )

    # S3: Redundant sibling cluster S1a/S1b/S1c crowding out orthogonal S2/S3
    s3 = SharedEvidenceScenario(
        name="S3_redundant_sibling_crowding",
        docs=(
            SharedDocEvidence("S1a", 150_000, 160_000, 120_000, (98_000,      0,      0)),
            SharedDocEvidence("S1b", 148_000, 158_000, 118_000, (96_000,      0,      0)),
            SharedDocEvidence("S1c", 146_000, 156_000, 116_000, (94_000,      0,      0)),
            SharedDocEvidence("S2",  120_000, 130_000,  80_000, (     0, 92_000,      0)),
            SharedDocEvidence("S3",  118_000, 128_000,  78_000, (     0,      0, 90_000)),
        ),
        required_ids=frozenset({"S1a", "S2", "S3"}),
        max_k=3,
    )

    # S4: Spurious/incorrect aspect split (pure coverage gets fooled by spurious token hits)
    s4 = SharedEvidenceScenario(
        name="S4_incorrect_aspect_split_noise_trap",
        docs=(
            SharedDocEvidence("UnifiedTrue", 190_000, 210_000, 160_000, (40_000, 42_000)),
            SharedDocEvidence("NoiseA",       15_000,  10_000,       0, (95_000,      0)),
            SharedDocEvidence("NoiseB",       12_000,   9_000,       0, (     0, 94_000)),
        ),
        required_ids=frozenset({"UnifiedTrue"}),
        max_k=1,
    )

    # S5: Mandatory rule lock on S1 covers aspect 0 -> reveals lambda sensitivity when S1_dup has high base_rel
    s5 = SharedEvidenceScenario(
        name="S5_mandatory_rule_lock_lambda_boundary",
        docs=(
            SharedDocEvidence("S1",     160_000, 170_000, 140_000, (99_000,      0,      0)),
            SharedDocEvidence("S1_dup", 155_000, 165_000, 135_000, (95_000,      0,      0)),
            SharedDocEvidence("S2",     100_000, 110_000,  70_000, (     0, 90_000,      0)),
            SharedDocEvidence("S3",      98_000, 108_000,  68_000, (     0,      0, 88_000)),
        ),
        required_ids=frozenset({"S1", "S2", "S3"}),
        locked_ids=("S1",),
        max_k=3,
    )

    # S6: Moderate-coverage generalist (0.52 each) genuinely wins Step-1 greedy xQuAD & Coverage, failing S1..S3 recovery!
    s6 = SharedEvidenceScenario(
        name="S6_moderate_generalist_greedy_step1_trap",
        docs=(
            SharedDocEvidence("S1", 110_000, 120_000, 90_000, (95_000,  2_000,  2_000)),
            SharedDocEvidence("S2", 105_000, 115_000, 88_000, ( 2_000, 95_000,  2_000)),
            SharedDocEvidence("S3", 100_000, 110_000, 85_000, ( 2_000,  2_000, 95_000)),
            SharedDocEvidence("G",  112_000, 122_000, 91_000, (52_000, 52_000, 52_000)),
        ),
        required_ids=frozenset({"S1", "S2", "S3"}),
        max_k=3,
    )
    return [s1, s2, s3, s4, s5, s6]
