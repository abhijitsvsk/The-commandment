import json

with open('commandment_phase1/benchmark_results.json', 'r', encoding='utf-8') as f:
    bench = json.load(f)

for split in ['dev_details', 'holdout_details']:
    print(f"=== {split} ===")
    for m in ['Method A: Exact Term Match', 'Method B: BM25 Metadata Only', 'Method C: BM25 Metadata + Body']:
        print(f"\nMethod: {m}")
        details = bench[split][m]
        for item in details:
            if item['id'] in ['DEV-14', 'HOLD-08', 'HOLD-09']:
                print(f"  {item['id']} retrieved skills: {[x['skill'] for x in item['retrieved_top8']]}")
