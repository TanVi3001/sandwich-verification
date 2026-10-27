from collections import Counter


def summarize_reports(reports):
    reports = list(reports)
    return dict(total_cases=len(reports),
        by_kind=dict(Counter(report["kind"] for report in reports)),
        verdict_counts=dict(Counter(report["verdict"] for report in reports)),
        reason_counts=dict(Counter(reason for report in reports for reason in report["reason_codes"])),
        original_matches=sum(bool((r.get("original_comparison") or {}).get("matched")) for r in reports),
        original_comparisons=sum(r.get("original_comparison") is not None for r in reports),
        comparable_output_effects=sum((r.get("effect") or {}).get("delta_output_raw") is not None for r in reports),
        note="Counts for the supplied cases only; not accuracy, recall, or network prevalence.")
