import json
import os

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(BASE_DIR, "benchmark_v1_4_results.json"), "r", encoding="utf-8") as f:
    res = json.load(f)

dev_summary = res["development_set"]["summary"]
hold_summary = res["held_out_exploratory_set"]["summary"]
dev_details = res["development_set"]["details"]
hold_details = res["held_out_exploratory_set"]["details"]

rrf_key = "Method F: Reciprocal Rank Fusion (B+C, k=60)"
print("Dev RRF no-skill summary:\n", json.dumps(dev_summary[rrf_key]["no_skill_negative_controls"], indent=2))

for p in dev_details[rrf_key]:
    if p["requirement_class"] == "NO_SKILL_NEEDED":
        print(f"DEV Prompt: {p['id']} | is_false_positive: {p.get('is_false_positive')} | top_score: {p.get('top_score')}")
        for c in p.get("retrieved_top8", [])[:5]:
            print(f"   candidate: {c['skill']} | rrf_score: {c['score']} | matched: {c.get('matched_terms', [])}")

print("\nHoldout RRF no-skill summary:\n", json.dumps(hold_summary[rrf_key]["no_skill_negative_controls"], indent=2))

for p in hold_details[rrf_key]:
    if p["requirement_class"] == "NO_SKILL_NEEDED":
        print(f"HOLD Prompt: {p['id']} | is_false_positive: {p.get('is_false_positive')} | top_score: {p.get('top_score')}")
        for c in p.get("retrieved_top8", [])[:5]:
            print(f"   candidate: {c['skill']} | rrf_score: {c['score']} | matched: {c.get('matched_terms', [])}")

# Let's inspect what Method B and Method C raw scores were for these negative prompts!
b_key = "Method B: BM25 Metadata Only"
c_key = "Method C: BM25 Metadata + Body"

print("\n--- Raw BM25 Scores for Dev Negative Controls ---")
for p in dev_details[b_key]:
    if p["requirement_class"] == "NO_SKILL_NEEDED":
        top = p.get("retrieved_top8", [])
        score_b = top[0]["score"] if top else 0.0
        cand_b = top[0]["skill"] if top else "None"
        print(f"Prompt {p['id']} (Method B): top_score={score_b:.3f} ({cand_b})")

for p in dev_details[c_key]:
    if p["requirement_class"] == "NO_SKILL_NEEDED":
        top = p.get("retrieved_top8", [])
        score_c = top[0]["score"] if top else 0.0
        cand_c = top[0]["skill"] if top else "None"
        print(f"Prompt {p['id']} (Method C): top_score={score_c:.3f} ({cand_c})")

print("\n--- Raw BM25 Scores for Holdout Negative Controls ---")
for p in hold_details[b_key]:
    if p["requirement_class"] == "NO_SKILL_NEEDED":
        top = p.get("retrieved_top8", [])
        score_b = top[0]["score"] if top else 0.0
        cand_b = top[0]["skill"] if top else "None"
        print(f"Prompt {p['id']} (Method B): top_score={score_b:.3f} ({cand_b})")

for p in hold_details[c_key]:
    if p["requirement_class"] == "NO_SKILL_NEEDED":
        top = p.get("retrieved_top8", [])
        score_c = top[0]["score"] if top else 0.0
        cand_c = top[0]["skill"] if top else "None"
        print(f"Prompt {p['id']} (Method C): top_score={score_c:.3f} ({cand_c})")
