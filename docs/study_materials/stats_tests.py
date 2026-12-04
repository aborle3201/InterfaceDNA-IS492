"""Paired statistical tests for the CP4 user study (Python standard library only).

    python docs/study_materials/stats_tests.py

Reads data/task_results.csv and data/survey_results.csv, aggregates to one
value per participant per condition, and runs:
  - Friedman test across the three conditions (chi-square approximation, df = 2),
    with Kendall's W as effect size;
  - pairwise Wilcoxon signed-rank tests with exact p-values (all 2^n sign
    assignments; zero differences dropped, ties get average ranks), Holm-corrected
    within each measure, with matched-pairs rank-biserial r as effect size.
Writes data/stats_results.csv. With n = 10 the results are exploratory.
"""
import csv
import itertools
import math
import pathlib
import statistics

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / 'data'
CONDS = ['InterfaceDNA', 'General chatbot', 'University pages']


def read(name):
    with open(DATA / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def per_participant(rows, field, agg):
    out = {}
    for pid in sorted({r['participant_id'] for r in rows}):
        out[pid] = {}
        for c in CONDS:
            vals = [float(r[field]) for r in rows if r['participant_id'] == pid and r['condition'] == c]
            out[pid][c] = agg(vals) if vals else None
    return {p: v for p, v in out.items() if all(x is not None for x in v.values())}


def ranks(values):
    """Average ranks (1-based) for a list of numbers."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    r = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def friedman(data):
    n, k = len(data), len(CONDS)
    rank_sums = [0.0] * k
    tie_term = 0.0
    for v in data.values():
        rr = ranks([v[c] for c in CONDS])
        for i, x in enumerate(rr):
            rank_sums[i] += x
        counts = {}
        for x in rr:
            counts[x] = counts.get(x, 0) + 1
        tie_term += sum(t ** 3 - t for t in counts.values())
    chi = 12 / (n * k * (k + 1)) * sum(s * s for s in rank_sums) - 3 * n * (k + 1)
    denom = 1 - tie_term / (n * (k ** 3 - k))
    chi = chi / denom if denom > 0 else float('nan')
    p = math.exp(-chi / 2) if k == 3 else float('nan')   # chi-square survival, df = 2
    w = chi / (n * (k - 1))
    return chi, p, w, {c: s / n for c, s in zip(CONDS, rank_sums)}


def wilcoxon(a, b):
    d = [x - y for x, y in zip(a, b) if x != y]
    n = len(d)
    if n == 0:
        return 0.0, 1.0, 0.0, 0
    r = ranks([abs(x) for x in d])
    w_plus = sum(ri for ri, di in zip(r, d) if di > 0)
    total = sum(r)
    observed = abs(w_plus - total / 2)
    extreme = sum(1 for signs in itertools.product((0, 1), repeat=n)
                  if abs(sum(ri for ri, s in zip(r, signs) if s) - total / 2) >= observed - 1e-9)
    p = extreme / 2 ** n
    rb = (w_plus - (total - w_plus)) / total
    return w_plus, p, rb, n


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = running
    return adj


def main():
    tasks, surveys = read('task_results.csv'), read('survey_results.csv')
    mean = statistics.mean
    measures = [
        ('Task success (proportion per participant)', per_participant(tasks, 'success_0_1', mean)),
        ('Time on task (mean seconds per participant)', per_participant(tasks, 'time_seconds', mean)),
        ('Unsupported claims (total per participant)', per_participant(tasks, 'unsupported_claims', sum)),
        ('Errors (total per participant)', per_participant(tasks, 'errors_count', sum)),
        ('SUS (0-100)', per_participant(surveys, 'sus_score_0_100', mean)),
        ('UMUX-Lite raw mean (1-7)', per_participant(surveys, 'umux_raw_mean_1_7', mean)),
        ('Trust (1-5)', per_participant(surveys, 'trust_1_5', mean)),
        ('Usefulness (1-5)', per_participant(surveys, 'usefulness_1_5', mean)),
        ('Confidence (1-5)', per_participant(surveys, 'confidence_1_5', mean)),
        ('Source clarity (1-5)', per_participant(surveys, 'source_clarity_1_5', mean)),
    ]
    out = []
    for name, data in measures:
        n = len(data)
        chi, p, w, mean_ranks = friedman(data)
        meds = {c: statistics.median(v[c] for v in data.values()) for c in CONDS}
        print(f'\n{name}  (n = {n})')
        print('  medians: ' + ', '.join(f'{c} {meds[c]:.2f}' for c in CONDS))
        print(f'  Friedman chi2(2) = {chi:.2f}, p = {p:.4f}, Kendall W = {w:.2f}')
        out.append({'measure': name, 'test': 'Friedman', 'comparison': 'all three', 'n': n,
                    'statistic': round(chi, 3), 'p': round(p, 5), 'p_holm': '', 'effect_size': round(w, 3),
                    'effect_size_name': "Kendall's W",
                    **{f'median_{c}': round(meds[c], 3) for c in CONDS}})
        pairs = list(itertools.combinations(CONDS, 2))
        res = [wilcoxon([data[p_][a] for p_ in data], [data[p_][b] for p_ in data]) for a, b in pairs]
        adj = holm([r[1] for r in res])
        for (a, b), (wp, pv, rb, nz), pa in zip(pairs, res, adj):
            print(f'  Wilcoxon {a} vs {b}: W+ = {wp:.1f} (n = {nz} non-zero), exact p = {pv:.4f}, Holm p = {pa:.4f}, r_rb = {rb:+.2f}')
            out.append({'measure': name, 'test': 'Wilcoxon signed-rank (exact)', 'comparison': f'{a} vs {b}', 'n': nz,
                        'statistic': round(wp, 3), 'p': round(pv, 5), 'p_holm': round(pa, 5), 'effect_size': round(rb, 3),
                        'effect_size_name': 'rank-biserial r (positive = first condition higher)',
                        **{f'median_{c}': round(meds[c], 3) for c in CONDS}})
    with open(DATA / 'stats_results.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f'\nWrote {DATA / "stats_results.csv"}')


if __name__ == '__main__':
    main()
