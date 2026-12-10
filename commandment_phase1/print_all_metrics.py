import json

with open('commandment_phase1/benchmark_v1_4_results.json', 'r', encoding='utf-8') as f:
    res = json.load(f)

for split in ['development_set', 'held_out_exploratory_set']:
    print(f"\n==================== FULL METRICS FOR {split.upper()} ====================")
    summary = res[split]['summary']
    methods = list(summary.keys())
    
    headers = ["Method", "Macro R@3", "Macro R@8", "Micro R@3", "Micro R@8", "AllReq@3", "AllReq@8", "Req P@3", "Req P@8", "Acc P@3", "Acc P@8", "MRR", "Ambig@3", "FP Rate"]
    print(f"{headers[0]:35} | " + " | ".join(f"{h:>9}" for h in headers[1:]))
    print("-" * 170)
    for m in methods:
        s = summary[m]
        rm = s['required_skill_metrics']
        macro3 = f"{rm['macro_recall']['at_3']['value']*100:.1f}%"
        macro8 = f"{rm['macro_recall']['at_8']['value']*100:.1f}%"
        micro3 = f"{rm['micro_recall']['at_3']['value']*100:.1f}%"
        micro8 = f"{rm['micro_recall']['at_8']['value']*100:.1f}%"
        all3 = f"{rm['all_required_hit_rate']['at_3']['value']*100:.1f}%"
        all8 = f"{rm['all_required_hit_rate']['at_8']['value']*100:.1f}%"
        req_p3 = f"{rm['precision_required']['at_3']:.3f}"
        req_p8 = f"{rm['precision_required']['at_8']:.3f}"
        acc_p3 = f"{rm['precision_acceptable']['at_3']:.3f}"
        acc_p8 = f"{rm['precision_acceptable']['at_8']:.3f}"
        mrr = f"{rm['mrr']:.3f}"
        amb3 = f"{s['ambiguous_tasks']['acceptable_hit_rate']['at_3']['value']*100:.1f}%" if s['sample_counts']['ambiguous_prompts'] > 0 else "N/A"
        fp = f"{s['no_skill_negative_controls']['false_positive_count']}/{s['sample_counts']['no_skill_negative_controls']}"
        
        row = [m[:35], macro3, macro8, micro3, micro8, all3, all8, req_p3, req_p8, acc_p3, acc_p8, mrr, amb3, fp]
        print(f"{row[0]:35} | " + " | ".join(f"{c:>9}" for c in row[1:]))
