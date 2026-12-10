import json
import os

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(BASE_DIR, "benchmark_v1_4_results.json"), "r", encoding="utf-8") as f:
    res = json.load(f)

for split in ["development_set", "held_out_exploratory_set"]:
    print(f"\n=================== {split} ===================")
    b_details = {p["id"]: p for p in res[split]["details"]["Method B: BM25 Metadata Only"]}
    c_details = {p["id"]: p for p in res[split]["details"]["Method C: BM25 Metadata + Body"]}
    rrf_details = {p["id"]: p for p in res[split]["details"]["Method F: Reciprocal Rank Fusion (B+C, k=60)"]}

    for pid in sorted(rrf_details.keys()):
        p_rrf = rrf_details[pid]
        p_b = b_details[pid]
        p_c = c_details[pid]
        
        req_class = p_rrf["requirement_class"]
        case_type = p_rrf.get("case_type", "")
        
        score_b = p_b.get("top_score", 0.0)
        score_c = p_c.get("top_score", 0.0)
        max_underlying = max(score_b, score_c)
        
        top_cand_b = p_b["retrieved_top8"][0]["skill"] if p_b.get("retrieved_top8") else "None"
        top_cand_c = p_c["retrieved_top8"][0]["skill"] if p_c.get("retrieved_top8") else "None"
        top_cand_rrf = p_rrf["retrieved_top8"][0]["skill"] if p_rrf.get("retrieved_top8") else "None"
        
        print(f"{pid:7s} | {req_class:20s} | {case_type:15s} | B: {score_b:6.2f} ({top_cand_b[:18]:18s}) | C: {score_c:6.2f} ({top_cand_c[:18]:18s}) | max: {max_underlying:6.2f} | RRF top: {top_cand_rrf}")
