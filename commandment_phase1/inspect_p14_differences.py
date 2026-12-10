import json

with open('commandment_phase1/benchmark_v1_4_results.json', 'r', encoding='utf-8') as f:
    res = json.load(f)

dev_details = res['development_set']['details']
eligible_pids = [p['id'] for p in dev_details['Method C: BM25 Metadata + Body'] if p['required_skills']]

for pid in eligible_pids:
    c_item = next(x for x in dev_details['Method C: BM25 Metadata + Body'] if x['id'] == pid)
    f_item = next(x for x in dev_details['Method F: Reciprocal Rank Fusion (B+C, k=60)'] if x['id'] == pid)
    e2_item = next(x for x in dev_details['Method E2: BM25F (Metadata:Body = 3:1)'] if x['id'] == pid)
    b_item = next(x for x in dev_details['Method B: BM25 Metadata Only'] if x['id'] == pid)
    
    req = c_item['required_skills']
    c_ranks = {s: (next((i+1 for i, x in enumerate(c_item['retrieved_top8']) if x['skill'] == s), '>8')) for s in req}
    f_ranks = {s: (next((i+1 for i, x in enumerate(f_item['retrieved_top8']) if x['skill'] == s), '>8')) for s in req}
    e2_ranks = {s: (next((i+1 for i, x in enumerate(e2_item['retrieved_top8']) if x['skill'] == s), '>8')) for s in req}
    b_ranks = {s: (next((i+1 for i, x in enumerate(b_item['retrieved_top8']) if x['skill'] == s), '>8')) for s in req}
    
    if c_ranks != f_ranks or c_ranks != e2_ranks:
        print(f"\n[{pid}] Prompt: \"{c_item['prompt']}\"")
        print(f"  Req: {req}")
        print(f"  Method B Ranks:  {b_ranks}")
        print(f"  Method C Ranks:  {c_ranks}")
        print(f"  Method E2 Ranks: {e2_ranks}")
        print(f"  Method F Ranks:  {f_ranks}")
