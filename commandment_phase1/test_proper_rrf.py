import json

with open('commandment_phase1/benchmark_v1_results.json', 'r', encoding='utf-8') as f:
    bench = json.load(f)

# Let's inspect Method B and Method C raw scores
with open('commandment_phase1/profiles.json', 'r', encoding='utf-8') as f:
    profiles = json.load(f)

# Let's test standard RRF where only documents with score > 0 are considered retrieved by that system
# and if score == 0, rank contribution is 0 (i.e. rank = infinity)
def test_proper_rrf(p_id):
    b_cand = bench['development_set']['details']['Method B: BM25 Metadata Only']
    c_cand = bench['development_set']['details']['Method C: BM25 Metadata + Body']
    
    b_item = next(x for x in b_cand if x['id'] == p_id)
    c_item = next(x for x in c_cand if x['id'] == p_id)
    
    # In benchmark_v1_results, retrieved_top8 has score > 0
    print(f"[{p_id}] Prompt: {b_item['prompt']}")
    print("Method B top8:")
    for x in b_item['retrieved_top8']:
        print(f"  {x['rank']}: {x['skill']} (score={x['score']})")
    print("Method C top8:")
    for x in c_item['retrieved_top8']:
        print(f"  {x['rank']}: {x['skill']} (score={x['score']})")

test_proper_rrf('DEV-16')
test_proper_rrf('DEV-03')
