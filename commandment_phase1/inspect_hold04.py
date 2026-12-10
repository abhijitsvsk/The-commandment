import json
import os

BASE_DIR = r"d:\Z_shared\Gravity needs\decide\commandment_phase1"

with open(os.path.join(BASE_DIR, "benchmark_v1_4_results.json"), "r", encoding="utf-8") as f:
    res = json.load(f)

for p in res['held_out_exploratory_set']['details']['Method C: BM25 Metadata + Body']:
    if p['id'] == 'HOLD-04':
        print('HOLD-04 in Method C:')
        for c in p.get('retrieved_top8', [])[:5]:
            print(f"  {c['skill']}: score={c['score']:.2f}, matched={c.get('matched_terms', [])}")

for p in res['held_out_exploratory_set']['details']['Method B: BM25 Metadata Only']:
    if p['id'] == 'HOLD-04':
        print('HOLD-04 in Method B:')
        for c in p.get('retrieved_top8', [])[:5]:
            print(f"  {c['skill']}: score={c['score']:.2f}, matched={c.get('matched_terms', [])}")
