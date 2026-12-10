import json

with open('commandment_phase1/benchmark_v1_results.json', 'r', encoding='utf-8') as f:
    res = json.load(f)

for split_name in ['development_set', 'held_out_exploratory_set']:
    print(f"\n=== {split_name} Negative Controls ===")
    details = res[split_name]['details']
    for pid in ['DEV-05', 'DEV-06', 'HOLD-03', 'HOLD-04']:
        # check if in this split
        items = [x for x in details['Method C: BM25 Metadata + Body'] if x['id'] == pid]
        if not items:
            continue
        print(f"\nPrompt {pid}: \"{items[0]['prompt']}\"")
        for m in ['Method A: Exact Term Match', 'Method B: BM25 Metadata Only', 'Method C: BM25 Metadata + Body']:
            rec = next(x for x in details[m] if x['id'] == pid)
            top1 = rec['retrieved_top8'][0]
            print(f"  {m[:10]}: top_score={rec['top_score']:.2f} ({top1['skill']}) | FP={rec['is_false_positive']}")
