"""Analyze collected anonymized study CSVs (no synthetic participant results).

Usage from repository root:
  python docs/study_materials/analyze_study.py \
    docs/study_materials/data/task_results.csv \
    docs/study_materials/data/survey_results.csv
Only runs once actual participant observations have been collected.
"""
import csv
import math
import statistics
import sys
from collections import defaultdict


def rows(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        n = float(v)
        return n if math.isfinite(n) else None
    except (TypeError, ValueError):
        return None


def summary(vals):
    vals = [v for v in vals if v is not None]
    if not vals:
        return 'no data'
    return f'n={len(vals)}, mean={statistics.mean(vals):.2f}, median={statistics.median(vals):.2f}'


def sus(row):
    vals = [num(row.get(f'sus_{i}')) for i in range(1, 11)]
    if any(x is None or not 1 <= x <= 5 for x in vals):
        return None
    return 2.5 * sum((x-1 if i % 2 else 5-x) for i,x in enumerate(vals, start=1))


def run(task_path, survey_path):
    tasks, surveys = rows(task_path), rows(survey_path)
    if not tasks or not surveys:
        raise SystemExit('No actual study observations found. Populate both CSVs before analysis.')
    by_condition = defaultdict(list)
    for r in tasks:
        by_condition[r.get('condition', '')].append(r)
    print('TASK RESULTS (descriptive only; no unverified causal claims)')
    for cond, rs in sorted(by_condition.items()):
        successes = [num(r.get('success_0_1')) for r in rs]
        successes = [s for s in successes if s in (0,1)]
        rate = f'{sum(successes)}/{len(successes)} = {100*sum(successes)/len(successes):.1f}%' if successes else 'no scored outcomes'
        print(f'{cond}: success={rate}; time {summary([num(r.get("time_seconds")) for r in rs])}; unsupported claims {summary([num(r.get("unsupported_claims")) for r in rs])}')
    grouped = defaultdict(list)
    for r in surveys:
        grouped[r.get('condition', '')].append(r)
    print('\nSURVEYS (condition-level, exploratory)')
    for cond, rs in sorted(grouped.items()):
        print(f'{cond}: SUS {summary([sus(r) for r in rs])}; UMUX raw mean {summary([statistics.mean([float(r["umux_1"]),float(r["umux_2"])]) if num(r.get("umux_1")) is not None and num(r.get("umux_2")) is not None else None for r in rs])}')
        for field in ('trust_1_5','usefulness_1_5','confidence_1_5'):
            print(f'  {field}: {summary([num(r.get(field)) for r in rs])}')
    print('\nReport participants and missing responses separately; use paired tests only after verifying repeated-measure completeness and task assignment.')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('Usage: analyze_study.py task_results.csv survey_results.csv')
    run(*sys.argv[1:])
