import json

with open('commandment_phase1/benchmark_results.json', 'r', encoding='utf-8') as f:
    raw = json.load(f)

with open('commandment_phase1/labels_dev.jsonl', 'r', encoding='utf-8') as f:
    dev_labels = {item['id']: item for item in [json.loads(line) for line in f]}
with open('commandment_phase1/labels_holdout.jsonl', 'r', encoding='utf-8') as f:
    holdout_labels = {item['id']: item for item in [json.loads(line) for line in f]}

# Decision 2: HOLD-06 required_skills -> []
holdout_labels['HOLD-06']['required_skills'] = []
holdout_labels['HOLD-06']['acceptable_skills'] = ['cookie-debugging', 'modern-web-guidance']
holdout_labels['HOLD-06']['no_skill_required'] = False

methods = [
    'Method A: Exact Term Match',
    'Method B: BM25 Metadata Only',
    'Method C: BM25 Metadata + Body',
    'Method D: BM25 Body + Aliases'
]

splits = [
    ('Development Set', dev_labels, raw['dev_details']),
    ('Held-Out Set', holdout_labels, raw['holdout_details'])
]

for s_name, labels, details_dict in splits:
    print(f'================ {s_name} ================')
    eligible_pids = [pid for pid, l in labels.items() if len(l['required_skills']) > 0]
    total_req_labels = sum(len(labels[pid]['required_skills']) for pid in eligible_pids)
    print(f'Total Prompts: {len(labels)}, Eligible (Required > 0): {len(eligible_pids)}, Total Required Skill Labels: {total_req_labels}')
    
    for m in methods:
        prompt_map = {item['id']: item for item in details_dict[m]}
        print(f'\n--- {m} ---')
        for k in [3, 5, 8]:
            per_prompt = {}
            retrieved_req_total = 0
            all_req_hits = 0
            
            for pid in eligible_pids:
                req = set(labels[pid]['required_skills'])
                retrieved_k = [x['skill'] for x in prompt_map[pid]['retrieved_top8'][:k]]
                hits = req.intersection(retrieved_k)
                recall = len(hits) / len(req)
                per_prompt[pid] = recall
                retrieved_req_total += len(hits)
                if len(hits) == len(req):
                    all_req_hits += 1
            
            macro_recall = sum(per_prompt.values()) / len(eligible_pids)
            micro_recall = retrieved_req_total / total_req_labels
            all_req_rate = all_req_hits / len(eligible_pids)
            
            print(f'  k={k}: Macro Recall = {macro_recall*100:6.2f}% | Micro Recall = {micro_recall*100:6.2f}% ({retrieved_req_total}/{total_req_labels}) | All-Req Hit Rate = {all_req_rate*100:6.2f}% ({all_req_hits}/{len(eligible_pids)})')

    # Also evaluate ambiguous prompts (where required_skills == [] but no_skill_required == False)
    ambiguous_pids = [pid for pid, l in labels.items() if len(l['required_skills']) == 0 and not l.get('no_skill_required', False)]
    print(f'\nAmbiguous Prompts ({len(ambiguous_pids)}): {ambiguous_pids}')
    for m in methods:
        prompt_map = {item['id']: item for item in details_dict[m]}
        print(f'  [{m}] Acceptable Hit Rate:')
        for k in [3, 5, 8]:
            hits = 0
            for pid in ambiguous_pids:
                acc = set(labels[pid].get('acceptable_skills', []))
                retrieved_k = [x['skill'] for x in prompt_map[pid]['retrieved_top8'][:k]]
                if acc.intersection(retrieved_k):
                    hits += 1
            print(f'    k={k}: {hits}/{len(ambiguous_pids)} ({hits/len(ambiguous_pids)*100:.1f}%)')
