import json

with open("d:/Z_shared/Gravity needs/decide/commandment_phase1/benchmark_results.json", "r") as f:
    d = json.load(f)

for split_name, details_key in [("DEV", "dev_details"), ("HOLDOUT", "holdout_details")]:
    print(f"=== {split_name} MISSES ===")
    for item in d[details_key]["Method D: BM25 Body + Aliases"]:
        if not item.get("no_skill_required") and item.get("recall_at_8", 1.0) < 1.0:
            top_retrieved = [x["skill"] for x in item["retrieved_top8"][:4]]
            print(item["id"], "required:", item["required_skills"], "r@8:", item.get("recall_at_8"), "retrieved:", top_retrieved)
