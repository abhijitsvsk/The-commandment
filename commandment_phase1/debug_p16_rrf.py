import json

with open('commandment_phase1/benchmark_v1_4_results.json', 'r', encoding='utf-8') as f:
    res = json.load(f)

p16 = next(x for x in res['development_set']['details']['Method F: Reciprocal Rank Fusion (B+C, k=60)'] if x['id'] == 'DEV-16')
print("DEV-16 top8 in benchmark_v1_4_results:")
for x in p16['retrieved_top8']:
    print(f"  Rank {x['rank']}: {x['skill']} (score={x['score']})")

p16_c = next(x for x in res['development_set']['details']['Method C: BM25 Metadata + Body'] if x['id'] == 'DEV-16')
print("\nDEV-16 top8 in Method C:")
for x in p16_c['retrieved_top8']:
    print(f"  Rank {x['rank']}: {x['skill']} (score={x['score']})")
