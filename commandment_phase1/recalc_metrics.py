import json

with open("d:/Z_shared/Gravity needs/decide/commandment_phase1/benchmark_results.json", "r") as f:
    results = json.load(f)

for split_name, details_key, eval_key in [("DEV", "dev_details", "dev_evaluation"), ("HOLDOUT", "holdout_details", "holdout_evaluation")]:
    print(f"\n==================== {split_name} SET ====================")
    for m in ["Method C: BM25 Metadata + Body", "Method D: BM25 Body + Aliases"]:
        items = results[details_key][m]
        print(f"\n--- {m} ---")
        
        # Current implementation in retrieval_benchmark.py
        current_recalls_8 = []
        # Correct implementation: ONLY prompts with non-empty required_skills
        strict_recalls_8 = []
        strict_recalls_3 = []
        
        for item in items:
            pid = item["id"]
            if item.get("no_skill_required"):
                continue
            req = item.get("required_skills", [])
            retrieved = [x["skill"] for x in item.get("retrieved_top8", [])]
            
            # What retrieval_benchmark.py did:
            r8_cur = item.get("recall_at_8")
            current_recalls_8.append(r8_cur)
            
            # If required_skills is empty:
            if not req:
                print(f"  {pid}: Ambiguous prompt with required_skills=[]. Current code assigned r@8={r8_cur}!")
            else:
                hits8 = len(set(req).intersection(set(retrieved[:8])))
                hits3 = len(set(req).intersection(set(retrieved[:3])))
                r8_strict = hits8 / len(req)
                r3_strict = hits3 / len(req)
                strict_recalls_8.append(r8_strict)
                strict_recalls_3.append(r3_strict)
                print(f"  {pid}: req={req}, hits@8={hits8}/{len(req)}, r@8={r8_strict:.2f}")

        print(f"\nReported metric: {results[eval_key][m]['recall_at_8']:.4f} (over {len(current_recalls_8)} prompts, including 2 ambiguous prompts counted as 1.0)")
        print(f"Strict Required-Skill Recall@8 (excluding req=[]): {sum(strict_recalls_8)/len(strict_recalls_8):.4f} ({sum(strict_recalls_8)}/{len(strict_recalls_8)} over {len(strict_recalls_8)} prompts)")
        print(f"Strict Required-Skill Recall@3 (excluding req=[]): {sum(strict_recalls_3)/len(strict_recalls_3):.4f} ({sum(strict_recalls_3)}/{len(strict_recalls_3)} over {len(strict_recalls_3)} prompts)")
