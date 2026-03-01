def allocate_hours(subject_info, total_available_hours, baseline_hours=None):
    if baseline_hours is None:
        baseline_hours = {s['subject']: 1 for s in subject_info}
    factor = 2.0
    weights = {}
    for s in subject_info:
        b = baseline_hours.get(s['subject'], 1)
        weights[s['subject']] = b * (1 + factor * s['effective_weak'])
    total_weight = sum(weights.values()) if weights else 1
    raw = {subj: (weights[subj] / total_weight) * total_available_hours for subj in weights}
    final = {}
    for subj, h in raw.items():
        final[subj] = round(max(0.25, h), 2)
    diff = round(total_available_hours - sum(final.values()), 2)
    if abs(diff) >= 0.01:
        sorted_subs = sorted(subject_info, key=lambda x: x['effective_weak'], reverse=True)
        i = 0
        while abs(diff) >= 0.01 and i < len(sorted_subs):
            subj = sorted_subs[i]['subject']
            final[subj] = round(final[subj] + (0.01 if diff > 0 else -0.01), 2)
            diff = round(total_available_hours - sum(final.values()), 2)
            i = (i+1) % len(sorted_subs)
    return final
