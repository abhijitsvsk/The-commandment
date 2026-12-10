import json
from collections import Counter
import math
import re

# Load benchmark v1 results to inspect the rankings from Method B and Method C
with open('commandment_phase1/benchmark_v1_results.json', 'r', encoding='utf-8') as f:
    bench = json.load(f)

k_rrf = 60

for split in ['development_set', 'held_out_exploratory_set']:
    print(f"\n==================== RRF on {split} ====================")
    b_details = {item['id']: item for item in bench[split]['details']['Method B: BM25 Metadata Only']}
    c_details = {item['id']: item for item in bench[split]['details']['Method C: BM25 Metadata + Body']}

    for pid in b_details:
        b_item = b_details[pid]
        c_item = c_details[pid]
        req = b_item['required_skills']
        if not req:
            continue

        # In benchmark_v1_results, retrieved_top8 has top 8 skills.
        # But for full RRF, let's see ranks of req skills in B and C:
        b_skills = [x['skill'] for x in b_item['retrieved_top8']]
        c_skills = [x['skill'] for x in c_item['retrieved_top8']]

        # Compute RRF score over all skills appearing in top 8 of B or C:
        all_cands = set(b_skills + c_skills)
        rrf_scores = {}
        for cand in all_cands:
            r_b = b_skills.index(cand) + 1 if cand in b_skills else 100
            r_c = c_skills.index(cand) + 1 if cand in c_skills else 100
            rrf_scores[cand] = 1.0 / (k_rrf + r_b) + 1.0 / (k_rrf + r_c)

        ranked_rrf = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)
        top8_rrf = [x[0] for x in ranked_rrf[:8]]

        ranks = {s: (top8_rrf.index(s)+1 if s in top8_rrf else '>8') for s in req}
        all_hit = all(s in top8_rrf for s in req)
        top3_hit = all(s in top8_rrf[:3] for s in req)
        print(f"[{pid}] Req: {req} | RRF Top3: {top8_rrf[:3]} | Ranks: {ranks} | All-in-8: {all_hit} | All-in-3: {top3_hit}")
