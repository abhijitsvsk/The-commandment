import json

with open('commandment_phase1/benchmark_v1_results.json', 'r', encoding='utf-8') as f:
    res = json.load(f)

for split_name in ['development_set', 'held_out_exploratory_set']:
    print(f"\n==================== {split_name.upper()} ====================")
    details = res[split_name]['details']
    
    # Check all prompts for each method
    prompts = details['Method C: BM25 Metadata + Body']
    for p in prompts:
        pid = p['id']
        req = p['required_skills']
        if not req:
            continue
        
        # Collect top8 and recalls across methods
        row = {}
        for m in ['Method A: Exact Term Match', 'Method B: BM25 Metadata Only', 'Method C: BM25 Metadata + Body', 'Method D: BM25 Body + Aliases (Traceability Only)']:
            p_m = next(item for item in details[m] if item['id'] == pid)
            rec3 = p_m['per_prompt_recall']['recall_at_3']
            rec8 = p_m['per_prompt_recall']['recall_at_8']
            top8 = [x['skill'] for x in p_m['retrieved_top8']]
            row[m] = (rec3, rec8, top8)
        
        # If any method has rec8 < 1.0 or rec3 < 1.0 or differences:
        any_partial = any(row[m][1] < 1.0 or row[m][0] < 1.0 for m in row)
        if any_partial:
            print(f"\n[{pid}] Prompt: \"{p['prompt']}\"")
            print(f"  Required: {req} | Case Type: {p['case_type']}")
            for m in ['Method A: Exact Term Match', 'Method B: BM25 Metadata Only', 'Method C: BM25 Metadata + Body']:
                r3, r8, top8 = row[m]
                ranks = {s: (top8.index(s)+1 if s in top8 else '>8') for s in req}
                print(f"  {m[:10]}: Rec@3={r3:.2f}, Rec@8={r8:.2f} | Ranks={ranks} | Top3={top8[:3]}")

# Also inspect ambiguous and capability-gap prompts
print("\n==================== AMBIGUOUS & CAPABILITY GAP PROMPTS ====================")
for split_name in ['development_set', 'held_out_exploratory_set']:
    details = res[split_name]['details']
    for m in ['Method B: BM25 Metadata Only', 'Method C: BM25 Metadata + Body']:
        print(f"\nSplit: {split_name} | Method: {m}")
        for p in details[m]:
            if p['requirement_class'] == 'AMBIGUOUS_OR_UNCERTAIN':
                top3 = [(x['skill'], round(x['score'], 2)) for x in p['retrieved_top8'][:3]]
                top_score = p['top_score']
                print(f"  [{p['id']}] ({p['case_type']}): top_score={top_score} | Top3={top3}")
                if 'capability_gap_diagnostic' in p:
                    print(f"    Diagnostic: {p['capability_gap_diagnostic']}")
