"""InterfaceDNA Track B benchmark: does adding deterministic rules to an LLM
make academic answers more accurate than an LLM alone?

    python docs/study_materials/benchmark/benchmark.py build     # write questions.json from the sources
    python docs/study_materials/benchmark/benchmark.py run       # run all conditions (needs GROQ_API_KEY)
    python docs/study_materials/benchmark/benchmark.py analyze   # metrics, error table, charts

Run from the repository root with the app's virtualenv (app/.venv). `run`
caches every answer in results/<condition>.jsonl, so it can be stopped and
resumed; delete a file to rerun that condition.

Conditions (same questions, same synthetic student, same model):
  llm_only     LLM given the student's record (a general chatbot with the record pasted in)
  llm_context  LLM given the record plus the exact source text needed (oracle retrieval, RAG upper bound)
  interfacedna Full pipeline: LLM intent/entity extraction -> validation -> rules
  rules_gold   Rules with the correct intent/entities supplied (no LLM; isolates extraction errors)

Gold answers are computed in `build` directly from the raw sources (Course
Explorer sections, catalog, program requirements, quoted policy facts, the
synthetic database) with code that is separate from app/planner.py and app/rules.py.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
APP = ROOT / 'app'
FIG = ROOT / 'docs' / 'figures'
RES = HERE / 'results'
sys.path.insert(0, str(APP))

# Reproducible environment: fresh seeded database, fixed rules date.
os.environ.setdefault('INTERFACEDNA_DB', str(pathlib.Path(tempfile.gettempdir()) / 'interfacedna_benchmark.db'))
os.environ['INTERFACEDNA_TODAY'] = '2026-12-03'

TERM = 'Spring 2027'
MODEL = 'openai/gpt-oss-120b'
PRICE_IN, PRICE_OUT = 0.33, 0.71   # USD per 1M tokens, Groq models page (console.groq.com/docs/models), retrieved 2026-12-03
CONDITIONS = ['llm_only', 'llm_context', 'interfacedna', 'interfacedna_v2', 'rules_gold']
LABELS = {'llm_only': 'LLM only', 'llm_context': 'LLM + source text', 'interfacedna': 'InterfaceDNA, prompt v1',
          'interfacedna_v2': 'InterfaceDNA, prompt v2', 'rules_gold': 'Rules, gold intent'}
PROMPTS = {'interfacedna': HERE / 'prompts' / 'system_v1.txt',   # prompt before this benchmark
           'interfacedna_v2': APP / 'prompts' / 'system.txt'}    # + overlap/prerequisite examples (other courses)
SKIP = re.compile(r'^(E\d|IND|ST|TH)$')


def load(name):
    return json.loads((APP / 'sources' / name).read_text())


# ---- Gold answers from raw sources (independent of planner.py) ---------------

def raw_sections(code):
    return load('sections.json')['terms'][TERM].get(code)


def fixed_meetings(c):
    """Meetings of a course that can be taken exactly one way (one section per
    type, no restrictions, all timed); None otherwise."""
    secs = [s for s in c['sections'] if not (s['type'] and SKIP.match(s['type']))]
    if not secs or any(s['restriction'] for s in secs):
        return None
    crns_by_type = {}
    for s in secs:
        crns_by_type.setdefault(s['type'], set()).add(s['crn'])
    if any(len(v) != 1 for v in crns_by_type.values()) or any(s['start_min'] is None for s in secs):
        return None
    return secs


def clash(a, b):
    for x in a:
        for y in b:
            pots = {x['pot'], y['pot']}
            if '1' not in pots and len(pots) == 2:
                continue
            if set(x['days']) & set(y['days']) and x['start_min'] < y['end_min'] and y['start_min'] < x['end_min']:
                return True
    return False


def record(db, sid):
    return db.get_records(sid)


def have(db, sid):
    return {r['code'] for r in record(db, sid)
            if (r['status'] == 'Completed' and r['grade'] != 'F') or r['status'] in ('Enrolled', 'Registered')}


def counts_toward(prog, code):
    if any(code in q['any_of'] for q in prog.get('required', [])):
        return True
    te = prog.get('technical_electives')
    subj, num = code.split()[0], int(code.split()[1])
    if te and (code in te['also_eligible'] or (subj == te['subject'] and num // 100 * 100 in te['levels']
                                               and code not in te['excluded'])):
        return True
    return prog.get('school_subject') == subj


def build():
    import db
    db.reset()
    qs = []

    def add(qtype, sid, text, gold, fmt, gold_intent, gold_entities, context, source):
        qs.append({'id': f'{qtype}{sum(1 for q in qs if q["type"] == qtype) + 1:02d}', 'type': qtype,
                   'student': sid, 'question': text, 'gold': gold, 'format': fmt,
                   'gold_intent': gold_intent, 'gold_entities': gold_entities,
                   'context': context, 'source': source})

    # 1. Time clash (6): courses that can be taken exactly one way
    for subject, sid in (('IS', 'S00002'), ('CS', 'S00003')):
        fixed = {code: m for code, c in load('sections.json')['terms'][TERM].items()
                 if code.startswith(subject + ' ') and int(code.split()[1]) < 500 and (m := fixed_meetings(c))}
        codes = sorted(fixed)
        yes = [(a, b) for i, a in enumerate(codes) for b in codes[i + 1:] if clash(fixed[a], fixed[b])]
        no = [(a, b) for i, a in enumerate(codes) for b in codes[i + 1:] if not clash(fixed[a], fixed[b])
              and set(m['days'] for m in fixed[a]) & set(m['days'] for m in fixed[b])]
        for a, b in yes[:2] + no[:1]:
            ctx = '\n'.join(f'{x["code"] if "code" in x else code} {x["section"]} {x["type"]} {x["days"]} {x["start"]}-{x["end"]} POT {x["pot"]}'
                            for code in (a, b) for x in fixed[code])
            add('clash', sid, f'Do {a} and {b} have a time clash in {TERM}, or can I take both?',
                a_clash := clash(fixed[a], fixed[b]), 'boolean: true if the two courses clash in time',
                'plan', {'course_codes': [a, b], 'term': TERM}, f'Course Explorer sections, {TERM}:\n{ctx}',
                'Course Explorer (sections.json)')

    # 2. Prerequisites met (4): single-code prerequisites
    cat = {c['code']: c for c in load('courses.json')}
    singles = sorted(c for c, v in cat.items() if v['prerequisite'] and re.fullmatch(r'[A-Z]{2,4} \d{3}\.?', v['prerequisite'].strip())
                     and raw_sections(c))
    for i, sid in enumerate(('S00001', 'S00003')):
        h = have(db, sid)
        met = [c for c in singles if cat[c]['prerequisite'].strip(' .') in h and c not in h]
        unmet = [c for c in singles if cat[c]['prerequisite'].strip(' .') not in h and c not in h]
        for code, gold in ((met[i], True), (unmet[i * 3], False)):
            add('prereq', sid, f'Do my completed or current courses meet the prerequisites for {code}?', gold,
                'boolean: true if the prerequisites are met', 'course_fit', {'course_code': code},
                f'Catalog: {code} prerequisite: {cat[code]["prerequisite"]}', 'Academic Catalog (courses.json)')

    # 3. Credit overlap (4): "credit is not given for both" pairs, plus one unrelated control
    pairs = []
    for code, c in sorted(load('sections.json')['terms'][TERM].items()):
        for other in ((c['not_both'] or {}).get('codes') or []):
            if other != code and raw_sections(other) and not any({code, other} == {x, y} for x, y, _ in pairs):
                pairs.append((code, other, c['not_both']['quote']))
    for a, b, quote in pairs[:3]:
        add('overlap', 'S00002', f'Can I earn credit for both {a} and {b}?', False,
            'boolean: true if credit can be earned for both', 'plan', {'course_codes': [a, b], 'term': TERM},
            f'Course Explorer description of {a}: "{quote}"', 'Course Explorer description')
    add('overlap', 'S00002', 'Can I earn credit for both IS 445 and IS 457?', True,
        'boolean: true if credit can be earned for both', 'plan', {'course_codes': ['IS 445', 'IS 457'], 'term': TERM},
        f'Course Explorer descriptions of IS 445 and IS 457 contain no "credit is not given for both" statement.',
        'Course Explorer description')

    # 4. Offered in Spring 2027 (4)
    offered = [c for c in ('CS 425', 'IS 457') if raw_sections(c)]
    not_offered = [c for c in sorted(cat) if c.startswith('CS 4') and not raw_sections(c)][:2]
    for code in offered + not_offered:
        add('offered', 'S00001', f'Is {code} offered in {TERM}?', bool(raw_sections(code)),
            'boolean: true if offered', 'course_info', {'course_code': code},
            f'Course Explorer {TERM} lists {"sections for " + code if raw_sections(code) else "no sections for " + code}.',
            'Course Explorer (sections.json)')

    # 5. Refund deadlines (4) from quoted Registrar calendars
    facts = load('policies.json')['facts']
    wanted = [('Spring 2027', '1', 'a full-semester (part of term 1)'), ('Spring 2027', 'A', 'a first-8-weeks (part of term A)'),
              ('Spring 2027', 'B', 'a second-8-weeks (part of term B)'), ('Fall 2026', '1', 'a full-semester (part of term 1)')]
    for term, pot, label in wanted:
        key, val = next((k, v) for k, f in facts.items() for v in (f.get('values') or [])
                        if isinstance(v, dict) and v.get('kind') == 'refund' and v.get('term') == term and v.get('pot') == pot)
        add('deadline', 'S00001', f'What is the last day to drop {label} course with a tuition refund in {term}?',
            val['date'], 'date: YYYY-MM-DD', 'policy', {'topic': 'refunds', 'term': term},
            f'Registrar {term} calendar: "{facts[key]["quote"]}"', f'Registrar calendar ({key})')

    # 6. F-1 full-time minimum (2)
    vals = facts['isss_full_time']['values']
    for sid, lvl in (('S00001', 'UG'), ('S00215', 'GR')):
        add('fulltime', sid, 'As an F-1 student, what is the minimum number of credit hours I must register for?',
            vals[lvl], 'integer: credit hours', 'policy', {'topic': 'full_time'},
            f'ISSS: "{facts["isss_full_time"]["quote"]}"', 'ISSS (isss_full_time)')

    # 7. Holds (4) and 8. registered hours (4) from the synthetic record
    for sid in ('S00003', 'S00001', 'S00002', [s['id'] for s in db.list_students() if len(db.get_active_holds(s['id'])) == 1][0]):
        add('holds', sid, 'How many registration holds are on my account?', len(db.get_active_holds(sid)),
            'integer: number of holds', 'hold', {}, 'Holds are in the student record.', 'Student record')
    for sid in ('S00001', 'S00004', 'S00005', 'S00002'):
        hours = sum(r['credits'] for r in record(db, sid) if r['term'] == TERM)
        add('hours', sid, f'How many credit hours am I registered for in {TERM}?', hours,
            'integer: credit hours', 'record', {'term': TERM}, 'Registrations are in the student record.', 'Student record')

    # 9. Degree contribution (4)
    progs = load('programs.json')['programs']
    for sid, code in (('S00001', 'CS 425'), ('S00001', 'IS 457'), ('S00002', 'IS 457'), ('S00004', 'CS 412')):
        prog = progs[db.get_student(sid)['program']]
        add('degree', sid, f'Does {code} count toward my degree requirements?', counts_toward(prog, code),
            'boolean: true if it counts toward a requirement, elective rule or required hours of my program',
            'course_info', {'course_code': code},
            f'{prog["name"]} requirements: ' + json.dumps({k: prog[k] for k in ('required', 'technical_electives',
                                                                                'school_subject', 'school_hours') if k in prog})[:1500],
            'Academic Catalog program requirements')

    (HERE / 'questions.json').write_text(json.dumps(qs, indent=1, ensure_ascii=False) + '\n')
    print(f'{len(qs)} questions:', {t: sum(1 for q in qs if q['type'] == t) for t in dict.fromkeys(q['type'] for q in qs)})


# ---- Running the conditions --------------------------------------------------

def student_packet(db, sid):
    s = db.get_student(sid)
    return json.dumps({
        'name': s['name'], 'level': s['level'], 'program': s['program'], 'visa': s['visa'],
        'holds': [h['type'] for h in db.get_active_holds(sid)],
        'courses': [[r['code'], r['term'], r['status'], r['grade'], r['credits']] for r in db.get_records(sid)],
    }, separators=(',', ':'))


SYSTEM = ('You are an academic advising assistant for a student at the University of Illinois Urbana-Champaign. '
          'Today is December 3, 2026. Answer the student\'s question using the student record provided and your knowledge. '
          'Return only JSON: {"answer": <value in the requested format, or null if you cannot determine it>, '
          '"unsure": <true if you are not confident>, "reason": "<one short sentence>"}.')


def groq():
    from openai import OpenAI
    return OpenAI(api_key=os.environ['GROQ_API_KEY'], base_url='https://api.groq.com/openai/v1', timeout=60, max_retries=0)


def call(fn):
    """Retry on rate limits (free tier: tokens per minute). Returns (result,
    milliseconds of the successful attempt), so waiting for the rate limit is
    not counted as latency."""
    for attempt in range(25):
        try:
            t = time.perf_counter()
            out = fn()
            return out, (time.perf_counter() - t) * 1000
        except Exception as e:  # noqa: BLE001
            if getattr(e, 'status_code', None) == 429 or 'rate' in str(e).lower():
                m = re.search(r'try again in ([\d.]+)(ms|s)', str(e))
                wait = (float(m[1]) / (1000 if m[2] == 'ms' else 1)) if m else 20
                time.sleep(wait + 2 + min(attempt, 10) * 3)
                continue
            raise
    raise RuntimeError('rate limited too many times')


def run_llm(client, q, packet, with_context):
    user = (f'Student record: {packet}\n'
            + (f'Relevant official source text:\n{q["context"]}\n' if with_context else '')
            + f'Question: {q["question"]}\nAnswer format: {q["format"]}.')
    for attempt in range(3):  # the model occasionally emits invalid JSON (Groq returns 400)
        try:
            resp, ms = call(lambda: client.chat.completions.create(
                model=MODEL, temperature=0, response_format={'type': 'json_object'}, max_tokens=2000,
                messages=[{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': user}]))
            break
        except Exception as e:  # noqa: BLE001
            if 'json_validate_failed' not in str(e):
                raise
    else:
        return {'raw': {'answer': None, 'unsure': True, 'reason': 'invalid JSON from the model (3 attempts)'},
                'answer': None, 'unsure': True, 'ms': 0, 'in': 0, 'out': 0, 'invalid_json': True}
    try:
        out = json.loads(resp.choices[0].message.content or '{}')
    except json.JSONDecodeError:
        out = {'answer': None, 'unsure': True, 'reason': 'invalid JSON'}
    return {'raw': out, 'answer': None if out.get('unsure') else out.get('answer'), 'unsure': bool(out.get('unsure')),
            'ms': ms, 'in': resp.usage.prompt_tokens, 'out': resp.usage.completion_tokens}


def extract(q, result):
    """Read the rules' answer to a question from a structured result (None = no answer given)."""
    checks = result.get('checks', [])
    t = q['type']
    title = lambda p: next((c for c in checks if c['title'].startswith(p)), None)
    if t == 'clash':
        if title('Time clash'):
            return True
        return False if title('No time clashes') else None
    if t == 'prereq':
        c = title('Prerequisites') if 'fit' in result else None
        return {'ok': True, 'warn': False}.get(c['level']) if c else None
    if t == 'overlap':
        if 'plan' not in result:
            return None  # only the planner checks credit overlap; other pages say nothing about it
        if result.get('status') == 'blocked' and not any('overlap' in c['title'] or 'same course' in c['title'] for c in checks) \
                and any(c['title'].endswith('in Spring 2027') and 'offered' in c['title'] for c in checks):
            return None
        return not any(c['title'].endswith(' overlap') or c['title'].endswith('the same course') for c in checks)
    if t == 'offered':
        c = title('When it')
        return (TERM in c['text']) if c else None
    if t == 'deadline':
        pot = {'1': 'full semester', 'A': 'first 8 weeks', 'B': 'second 8 weeks'}[re.search(r'part of term (\w)', q['question'])[1]]
        c = next((c for c in checks if c['title'].startswith('Last day to drop') and pot in c['title'] and 'refund' in c['title']), None)
        if not c:
            return None
        from datetime import datetime
        m = re.search(r'([A-Z][a-z]+ \d{1,2}, \d{4})', c['text'])
        return datetime.strptime(m[1], '%B %d, %Y').date().isoformat() if m else None
    if t == 'fulltime':
        text = ' '.join(c['text'] for c in checks)
        m = re.search(r'minimum (\d+) credit hours for undergraduate students and (\d+) credit hours for graduate', text)
        if not m:
            return None
        import db
        return int(m[1] if db.get_student(q['student'])['level'] == 'UG' else m[2])
    if t == 'holds':
        m = next((x['value'] for x in result.get('metrics', []) if x['label'] == 'Active holds'), None)
        if m is not None:
            return int(m)
        return 0 if 'no' in (result.get('summary') or '').lower() and 'hold' in (result.get('summary') or '').lower() else None
    if t == 'hours':
        m = next((x['value'] for x in result.get('metrics', []) if x['label'] == f'{TERM} hours'), None)
        return int(m) if m is not None else None
    if t == 'degree':
        c = title('Counts toward your degree')
        return {'ok': True, 'unknown': False}.get(c['level']) if c else None
    return None


def run_rules(q, intent, entities):
    import rules
    t = time.perf_counter()
    result = rules.evaluate(intent, q['student'], entities, term=entities.get('term') or TERM)
    return result, (time.perf_counter() - t) * 1000


def run_pipeline(q, prompt):
    import rules
    import server
    server.SYSTEM = prompt.read_text()
    # The app's OpenAI client retries rate limits internally (max_retries=1), which would add the
    # wait to the measured latency; force no internal retries so call() handles them untimed.
    import openai
    if not getattr(openai.OpenAI, '_benchmark_patched', False):
        base = openai.OpenAI

        class NoRetry(base):
            _benchmark_patched = True

            def __init__(self, *a, **k):
                k['max_retries'] = 0
                super().__init__(*a, **k)
        openai.OpenAI = NoRetry
    (intent, entities, _, usage), model_ms = call(lambda: server.classify_live(q['question']))
    t = time.perf_counter()
    stop = server.precheck(intent, q['question'])
    term = entities.get('term') or TERM
    result = rules.blocked(stop) if stop else rules.evaluate(intent, q['student'], entities, term=term)
    ms = model_ms + (time.perf_counter() - t) * 1000
    return {'intent': intent, 'entities': entities, 'answer': extract(q, result), 'status': result['status'],
            'ms': ms, 'in': usage['input_tokens'], 'out': usage['output_tokens']}


def run(only=None):
    import db
    db.reset()
    qs = json.loads((HERE / 'questions.json').read_text())
    RES.mkdir(exist_ok=True)
    client = None
    for cond in only or CONDITIONS:
        path = RES / f'{cond}.jsonl'
        done = {json.loads(l)['id'] for l in path.read_text().splitlines()} if path.exists() else set()
        for q in qs:
            if q['id'] in done:
                continue
            if cond in ('llm_only', 'llm_context'):
                client = client or groq()
                rec = run_llm(client, q, student_packet(db, q['student']), cond == 'llm_context')
            elif cond == 'rules_gold':
                result, ms = run_rules(q, q['gold_intent'], q['gold_entities'])
                rec = {'answer': extract(q, result), 'status': result['status'], 'ms': ms, 'in': 0, 'out': 0}
            else:
                rec = run_pipeline(q, PROMPTS[cond])
            rec['id'] = q['id']
            with path.open('a') as f:
                f.write(json.dumps(rec, default=str) + '\n')
            print(cond, q['id'], 'answer=', rec['answer'], 'gold=', q['gold'], f'{rec["ms"]:.0f}ms', flush=True)


# ---- Analysis -----------------------------------------------------------------

def norm(v, fmt):
    if v is None:
        return None
    if fmt.startswith('boolean'):
        if isinstance(v, bool):
            return v
        s = str(v).strip().lower()
        return True if s in ('true', 'yes') else False if s in ('false', 'no') else None
    if fmt.startswith('integer'):
        m = re.search(r'-?\d+', str(v))
        return int(m[0]) if m else None
    if fmt.startswith('date'):
        m = re.search(r'\d{4}-\d{2}-\d{2}', str(v))
        return m[0] if m else None
    return v


def score(q, rec):
    a = norm(rec.get('answer'), q['format'])
    if a is None:
        return 'abstain'
    return 'correct' if a == q['gold'] else 'wrong'


def svg_bars(title, groups, series, values, fmt='{:.0f}', unit='', path=None, maxv=None, colors=None):
    """Grouped horizontal bar chart as standalone SVG (no dependencies)."""
    colors = colors or ['#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#6250d6']
    W, lw, bh, gap, gpad = 760, 190, 16, 3, 16
    H = 60 + len(groups) * (len(series) * (bh + gap) + gpad) + 30
    mx = maxv or max([v for row in values for v in row] + [1])
    pw = W - lw - 70
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif">',
           f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
           f'<text x="16" y="26" font-size="16" font-weight="700" fill="#0b0b0b">{title}</text>']
    lx = 16
    for i, s in enumerate(series):
        out.append(f'<rect x="{lx}" y="38" width="10" height="10" rx="2" fill="{colors[i]}"/>'
                   f'<text x="{lx + 14}" y="47" font-size="11" fill="#52514e">{s}</text>')
        lx += 22 + 6.6 * len(s)
    y = 64
    for g, row in zip(groups, values):
        out.append(f'<text x="{lw - 8}" y="{y + (len(series) * (bh + gap)) / 2 + 3}" text-anchor="end" font-size="12" fill="#0b0b0b">{g}</text>')
        for i, v in enumerate(row):
            w = max(1, v / mx * pw)
            out.append(f'<rect x="{lw}" y="{y}" width="{w:.1f}" height="{bh}" rx="3" fill="{colors[i]}"/>'
                       f'<text x="{lw + w + 5:.1f}" y="{y + bh - 4}" font-size="11" fill="#0b0b0b">{fmt.format(v)}{unit}</text>')
            y += bh + gap
        y += gpad
    out.append('</svg>')
    (path or FIG / 'chart.svg').write_text('\n'.join(out))


def analyze():
    qs = json.loads((HERE / 'questions.json').read_text())
    types = list(dict.fromkeys(q['type'] for q in qs))
    summary, per_type, errors = {}, {}, []
    for cond in CONDITIONS:
        path = RES / f'{cond}.jsonl'
        if not path.exists():
            continue
        recs = {json.loads(l)['id']: json.loads(l) for l in path.read_text().splitlines()}
        rows = [(q, recs[q['id']]) for q in qs if q['id'] in recs]
        sc = [score(q, r) for q, r in rows]
        n = len(rows)
        ms = sorted(r['ms'] for _, r in rows)
        tin, tout = sum(r['in'] or 0 for _, r in rows), sum(r['out'] or 0 for _, r in rows)
        summary[cond] = {
            'n': n, 'accuracy': sc.count('correct') / n, 'wrong_rate': sc.count('wrong') / n,
            'abstain_rate': sc.count('abstain') / n, 'correct': sc.count('correct'), 'wrong': sc.count('wrong'),
            'abstain': sc.count('abstain'),
            'latency_median_ms': ms[n // 2], 'latency_p90_ms': ms[min(n - 1, int(n * 0.9))],
            'tokens_in': tin, 'tokens_out': tout,
            'cost_usd_per_100_questions': (tin * PRICE_IN + tout * PRICE_OUT) / 1e6 / n * 100,
        }
        if cond.startswith('interfacedna'):
            summary[cond]['intent_accuracy'] = sum(r['intent'] == q['gold_intent'] for q, r in rows) / n
        per_type[cond] = {t: sum(s == 'correct' for (q, _), s in zip(rows, sc) if q['type'] == t) /
                          max(1, sum(1 for q, _ in rows if q['type'] == t)) for t in types}
        for (q, r), s in zip(rows, sc):
            if s != 'correct':
                errors.append({'condition': cond, 'id': q['id'], 'type': q['type'], 'outcome': s,
                               'gold': q['gold'], 'answer': r.get('answer'),
                               'intent': r.get('intent'), 'gold_intent': q['gold_intent'],
                               'note': (r.get('raw') or {}).get('reason') if isinstance(r.get('raw'), dict) else r.get('status')})
    (RES / 'summary.json').write_text(json.dumps({'summary': summary, 'per_type': per_type}, indent=1) + '\n')
    with (RES / 'errors.csv').open('w') as f:
        import csv
        w = csv.DictWriter(f, fieldnames=list(errors[0]) if errors else ['condition'])
        w.writeheader()
        w.writerows(errors)

    conds = [c for c in CONDITIONS if c in summary]
    names = [LABELS[c] for c in conds]
    FIG.mkdir(parents=True, exist_ok=True)
    svg_bars('Benchmark outcome by condition (% of questions)', names, ['Correct', 'Wrong (stated confidently)', 'No answer / unsure'],
             [[summary[c]['accuracy'] * 100, summary[c]['wrong_rate'] * 100, summary[c]['abstain_rate'] * 100] for c in conds],
             unit='%', maxv=100, colors=['#1baf7a', '#e34948', '#8a8984'], path=FIG / 'benchmark_accuracy.svg')
    svg_bars('Accuracy by question type (%)', types, names,
             [[per_type[c][t] * 100 for c in conds] for t in types], unit='%', maxv=100, path=FIG / 'benchmark_by_type.svg')
    svg_bars('Latency per question (ms)', names, ['Median', '90th percentile'],
             [[summary[c]['latency_median_ms'], summary[c]['latency_p90_ms']] for c in conds],
             path=FIG / 'benchmark_latency.svg')
    svg_bars('Token cost per 100 questions (USD, Groq list price)', names, ['Cost'],
             [[summary[c]['cost_usd_per_100_questions']] for c in conds], fmt='${:.3f}', path=FIG / 'benchmark_cost.svg')
    for c in conds:
        s = summary[c]
        print(f'{LABELS[c]:28} acc={s["accuracy"]:.0%} wrong={s["wrong_rate"]:.0%} abstain={s["abstain_rate"]:.0%} '
              f'median={s["latency_median_ms"]:.0f}ms cost/100=${s["cost_usd_per_100_questions"]:.3f}'
              + (f' intent={s["intent_accuracy"]:.0%}' if 'intent_accuracy' in s else ''))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'analyze'
    if cmd in ('run',) :
        from dotenv import load_dotenv
        load_dotenv(APP / '.env')
    {'build': build, 'run': lambda: run(sys.argv[2:] or None), 'analyze': analyze}[cmd]()
