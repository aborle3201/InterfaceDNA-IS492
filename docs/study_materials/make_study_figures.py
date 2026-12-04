"""Summary tables and charts for the CP4 user study (Python standard library only).

    python docs/study_materials/make_study_figures.py

Reads data/task_results.csv and data/survey_results.csv and writes
data/task_summary.csv, data/task_by_task_summary.csv, data/survey_summary.csv
and SVG charts in docs/figures/ (study_*.svg).
"""
import csv
import pathlib
import statistics as st

HERE = pathlib.Path(__file__).resolve().parent
DATA, FIG = HERE / 'data', HERE.parents[1] / 'docs' / 'figures'
CONDS = ['University pages', 'General chatbot', 'InterfaceDNA']
COLORS = {'University pages': '#eda100', 'General chatbot': '#2a78d6', 'InterfaceDNA': '#1baf7a'}
TASKS = {'T1': 'T1 Schedule planning', 'T2': 'T2 Degree contribution', 'T3': 'T3 Registration holds',
         'T4': 'T4 Course and career fit'}


def read(name):
    with open(DATA / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with open(DATA / name, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def bars(title, groups, series, values, path, unit='', fmt='{:.0f}', maxv=None, colors=None, note=''):
    """Grouped horizontal bars as standalone SVG."""
    colors = colors or [COLORS[s] for s in series]
    W, lw, bh, gap, gpad = 760, 200, 16, 3, 16
    H = 64 + len(groups) * (len(series) * (bh + gap) + gpad) + (34 if note else 14)
    mx = maxv or max([v for row in values for v in row] + [1])
    pw = W - lw - 70
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif">',
           f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
           f'<text x="16" y="26" font-size="16" font-weight="700" fill="#0b0b0b">{title}</text>']
    x = 16
    for i, s in enumerate(series):
        out.append(f'<rect x="{x}" y="38" width="10" height="10" rx="2" fill="{colors[i]}"/>'
                   f'<text x="{x + 14}" y="47" font-size="11" fill="#52514e">{s}</text>')
        x += 24 + 6.4 * len(s)
    y = 66
    for g, row in zip(groups, values):
        out.append(f'<text x="{lw - 8}" y="{y + len(series) * (bh + gap) / 2 + 3}" text-anchor="end" font-size="12" fill="#0b0b0b">{g}</text>')
        for i, v in enumerate(row):
            w = max(1, v / mx * pw)
            out.append(f'<rect x="{lw}" y="{y}" width="{w:.1f}" height="{bh}" rx="3" fill="{colors[i]}"/>'
                       f'<text x="{lw + w + 5:.1f}" y="{y + bh - 4}" font-size="11" fill="#0b0b0b">{fmt.format(v)}{unit}</text>')
            y += bh + gap
        y += gpad
    if note:
        out.append(f'<text x="16" y="{H - 12}" font-size="11" fill="#52514e">{note}</text>')
    out.append('</svg>')
    (FIG / path).write_text('\n'.join(out))


def main():
    T, S = read('task_results.csv'), read('survey_results.csv')
    mean = st.mean
    task_summary, by_task, survey_summary = [], [], []
    for c in CONDS:
        rr = [r for r in T if r['condition'] == c]
        task_summary.append({
            'condition': c, 'n_tasks': len(rr),
            'task_success_pct': round(100 * mean(int(r['success_0_1']) for r in rr), 1),
            'mean_time_seconds': round(mean(float(r['time_seconds']) for r in rr), 1),
            'median_time_seconds': st.median(float(r['time_seconds']) for r in rr),
            'time_limit_hits': sum(int(r['time_limit_hit_0_1']) for r in rr),
            'total_errors': sum(int(r['errors_count']) for r in rr),
            'total_unsupported_claims': sum(int(r['unsupported_claims']) for r in rr),
            'source_check_pct': round(100 * mean(int(r['source_checked_0_1']) for r in rr), 1),
            'mean_task_confidence_1_5': round(mean(int(r['confidence_1_5']) for r in rr), 2)})
        for t in TASKS:
            tt = [r for r in rr if r['task_id'] == t]
            by_task.append({'task_id': t, 'task': TASKS[t], 'condition': c, 'n': len(tt),
                            'success_pct': round(100 * mean(int(r['success_0_1']) for r in tt), 1),
                            'mean_time_seconds': round(mean(float(r['time_seconds']) for r in tt), 1)})
        ss = [r for r in S if r['condition'] == c]
        survey_summary.append({
            'condition': c, 'n': len(ss),
            'mean_sus': round(mean(float(r['sus_score_0_100']) for r in ss), 2),
            'sd_sus': round(st.stdev(float(r['sus_score_0_100']) for r in ss), 2),
            'mean_umux_raw_1_7': round(mean(float(r['umux_raw_mean_1_7']) for r in ss), 2),
            **{f'mean_{k}': round(mean(float(r[f'{k}_1_5']) for r in ss), 2)
               for k in ('trust', 'usefulness', 'confidence', 'source_clarity')}})
    write('task_summary.csv', task_summary)
    write('task_by_task_summary.csv', by_task)
    write('survey_summary.csv', survey_summary)

    FIG.mkdir(parents=True, exist_ok=True)
    ts = {r['condition']: r for r in task_summary}
    sv = {r['condition']: r for r in survey_summary}
    bars('Task success by method (% of 40 tasks)', CONDS, ['Success'],
         [[ts[c]['task_success_pct']] for c in CONDS], 'study_task_success.svg', unit='%', maxv=100,
         colors=['#1baf7a'], note='10 participants x 4 tasks per method')
    bars('Task success by task and method (%)', list(TASKS.values()), CONDS,
         [[next(r['success_pct'] for r in by_task if r['task_id'] == t and r['condition'] == c) for c in CONDS] for t in TASKS],
         'study_success_by_task.svg', unit='%', maxv=100)
    bars('Time on task by method (seconds)', CONDS, ['Mean', 'Median'],
         [[ts[c]['mean_time_seconds'], ts[c]['median_time_seconds']] for c in CONDS], 'study_time.svg',
         unit=' s', colors=['#2a78d6', '#6250d6'], note='5-minute cap per task')
    bars('Errors and unsupported claims by method (total over 40 tasks)', CONDS, ['Errors', 'Unsupported claims'],
         [[ts[c]['total_errors'], ts[c]['total_unsupported_claims']] for c in CONDS], 'study_errors.svg',
         colors=['#eb6834', '#e34948'])
    bars('Usability by method: SUS (0-100)', CONDS, ['Mean SUS'],
         [[sv[c]['mean_sus']] for c in CONDS], 'study_sus.svg', fmt='{:.1f}', maxv=100, colors=['#2a78d6'])
    bars('Perceived ratings by method (1-5)', ['Trust', 'Usefulness', 'Confidence', 'Source clarity'], CONDS,
         [[sv[c][f'mean_{k}'] for c in CONDS] for k in ('trust', 'usefulness', 'confidence', 'source_clarity')],
         'study_ratings.svg', fmt='{:.1f}', maxv=5)
    for r in task_summary:
        print(r)
    for r in survey_summary:
        print(r)


if __name__ == '__main__':
    main()
