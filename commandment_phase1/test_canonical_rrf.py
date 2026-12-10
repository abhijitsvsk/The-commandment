import json

with open('commandment_phase1/benchmark_v1_results.json', 'r', encoding='utf-8') as f:
    bench = json.load(f)

k_rrf = 60

for split in ['development_set', 'held_out_exploratory_set']:
    print(f"\n==================== Canonical RRF on {split} ====================")
    b_cand = bench[split]['details']['Method B: BM25 Metadata Only']
    c_cand = bench[split]['details']['Method C: BM25 Metadata + Body']
    
    for item in b_cand:
        pid = item['id']
        req = item['required_skills']
        if not req:
            continue
        
        c_item = next(x for x in c_cand if x['id'] == pid)
        
        # Only non-zero score documents get rank
        b_retrieved = [x for x in item['retrieved_top8'] if x['score'] > 0]
        c_retrieved = [x for x in c_item['retrieved_top8'] if x['score'] > 0]
        
        b_ranks = {x['skill']: i+1 for i, x in enumerate(b_retrieved)}
        c_ranks = {x['skill']: i+1 for i, x in enumerate(c_retrieved)}
        
        all_skills = set(list(b_ranks.keys()) + list(c_ranks.keys()))
        
        scores = {}
        for s in all_skills:
            score = 0.0
            if s in b_ranks:
                score += 1.0 / (k_rrf + b_ranks[s])
            if s in c_ranks:
                score += 1.0 / (k_rrf + c_ranks[s])
            scores[s] = score
            
        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        top8 = [x[0] for x in ranked[:8]]
        
        ranks = {s: (top8.index(s)+1 if s in top8 else '>8') for s in req}
        all_in_8 = all(s in top8 for s in req)
        all_in_3 = all(s in top8[:3] for s in req)
        print(f"[{pid}] Req: {req} | Ranks: {ranks} | Top3: {top8[:3]} | All@8: {all_in_8} | All@3: {all_in_3}")
