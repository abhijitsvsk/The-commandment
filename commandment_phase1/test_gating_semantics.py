import json
import os

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(BASE_DIR, "benchmark_v1_4_results.json"), "r", encoding="utf-8") as f:
    res = json.load(f)

for split_name in ["development_set", "held_out_exploratory_set"]:
    print(f"\n=== Checking candidate-level vs query-level BM25 for {split_name} ===")
    rrf_prompts = res[split_name]["details"]["Method F: Reciprocal Rank Fusion (B+C, k=60)"]
    b_prompts = {p["id"]: p for p in res[split_name]["details"]["Method B: BM25 Metadata Only"]}
    c_prompts = {p["id"]: p for p in res[split_name]["details"]["Method C: BM25 Metadata + Body"]}

    for p in rrf_prompts:
        pid = p["id"]
        req_class = p["requirement_class"]
        top_rrf = p.get("retrieved_top8", [])
        if not top_rrf:
            print(f"{pid} ({req_class}): No candidates retrieved!")
            continue
        top_skill = top_rrf[0]["skill"]
        
        # Find score of top_skill in B and C
        b_cand = next((c for c in b_prompts[pid].get("retrieved_top8", []) if c["skill"] == top_skill), None)
        c_cand = next((c for c in c_prompts[pid].get("retrieved_top8", []) if c["skill"] == top_skill), None)
        
        score_b = b_cand["score"] if b_cand else 0.0
        score_c = c_cand["score"] if c_cand else 0.0
        cand_max_bm25 = max(score_b, score_c)
        
        query_top_b = b_prompts[pid].get("retrieved_top8", [{}])[0].get("score", 0.0)
        query_top_c = c_prompts[pid].get("retrieved_top8", [{}])[0].get("score", 0.0)
        query_max_bm25 = max(query_top_b, query_top_c)
        
        diff = query_max_bm25 - cand_max_bm25
        if diff > 0.001 or cand_max_bm25 < 10.0:
            print(f"{pid} ({req_class}): top_skill={top_skill} | cand_bm25={cand_max_bm25:.2f} | query_max_bm25={query_max_bm25:.2f} | diff={diff:.2f}")
