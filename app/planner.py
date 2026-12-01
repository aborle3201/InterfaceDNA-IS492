"""Registration planner, course-to-degree contribution and goal fit.

Deterministic, like rules.py: the model only supplies the intent and what the
student typed. University facts come from Course Explorer (sources/sections.json:
sections, meeting times, descriptions, "credit is not given for both" pairs), the
catalog (courses, prerequisites, program requirements) and quoted policy facts.
Goal profiles (sources/goals.json) are team-defined guidance, labelled as such.
"""
from __future__ import annotations

import functools
import itertools
import json
import re

import db
import rules
from rules import Report, blocked, course_level

CODE = re.compile(r'\b([A-Z]{2,4}) (\d{3})\b')
DAY_NAMES = {'M': 'Mon', 'T': 'Tue', 'W': 'Wed',
             'R': 'Thu', 'F': 'Fri', 'S': 'Sat', 'U': 'Sun'}
# exams, independent study, thesis
SKIP_TYPES = re.compile(r'^(E\d|IND|ST|TH)$')
SEARCH_LIMIT = 200_000


# ---- Source data --------------------------------------------------------------

@functools.lru_cache(maxsize=1)
def _sections():
    return db.load('sections.json')


@functools.lru_cache(maxsize=1)
def _goals():
    return db.load('goals.json')['profiles']


def term_courses(term):
    return _sections()['terms'].get(term, {})


def explorer(term, code):
    return term_courses(term).get(code)


def any_explorer(code):
    """Course Explorer data for a course from whichever loaded term has it."""
    for term in reversed(list(_sections()['terms'])):
        c = explorer(term, code)
        if c:
            return term, c
    return None, None


def cite_explorer(r, term, c):
    key = f'explorer:{term}:{c["code"]}'
    r.sources[key] = {
        'key': key, 'title': f'{c["code"]} {c["title"]} — Course Explorer, {term}',
        'publisher': 'Office of the Registrar', 'url': c['url'], 'document': None, 'page': None,
        'quote': (c['description'] or '')[:400], 'retrieved': _sections()['retrieved'],
        'synthetic': False,
    }
    return key


def credits_of(code, c=None):
    """(min, max) credit hours from the catalog, else from Course Explorer."""
    cat = db.get_course(code)
    if cat:
        return cat['credits_min'], cat['credits_max']
    nums = [int(n) for n in re.findall(
        r'\d+', (c or {}).get('credit_hours') or '')]
    return (min(nums), max(nums)) if nums else (None, None)


# ---- Prerequisites ------------------------------------------------------------

def prerequisite_text(code):
    cat = db.get_course(code)
    if cat and cat['prerequisite']:
        return cat['prerequisite'], 'catalog'
    _, c = any_explorer(code)
    m = re.search(r'Prerequisite:\s*([^\n]*)',
                  (c or {}).get('description') or '')
    return (m[1].strip(), 'explorer') if m else (None, None)


def prerequisite_status(text, have, concurrent=()):
    """Read 'A or B; C; credit or concurrent enrollment in D' as AND-groups of
    OR-alternatives. Returns (state, unmet groups) with state 'met' | 'unmet' |
    'unknown'. Groups without course codes (consent, standing) are 'unknown'."""
    if not text:
        return 'met', []
    groups = [g for part in text.split(';') for g in re.split(
        r'\band\b(?=[^;]*\b[A-Z]{2,4} \d{3})', part)]
    unmet, unknown = [], False
    for g in groups:
        codes = [f'{a} {b}' for a, b in CODE.findall(g)]
        if not codes:
            if g.strip(' .'):
                unknown = True
            continue
        ok = any(x in have for x in codes) or (
            'concurrent' in g.lower() and any(x in concurrent for x in codes))
        if not ok:
            if re.search(r'consent|equivalent|or instructor', g, re.I):
                unknown = True
            else:
                unmet.append(g.strip(' .'))
    if unmet:
        return 'unmet', unmet
    return ('unknown' if unknown else 'met'), []


def unlocks(code):
    """Catalog courses that list `code` in their prerequisites."""
    return sorted(c['code'] for c in db.list_courses_full()
                  if c['prerequisite'] and code in {f'{a} {b}' for a, b in CODE.findall(c['prerequisite'])})


# ---- Degree contribution ------------------------------------------------------

def degree_role(student, prog, code):
    """(level, text): how one course counts toward the student's program."""
    subject = code.split()[0]
    req = next((q for q in prog.get('required', [])
               if code in q['any_of']), None)
    te = prog.get('technical_electives')
    if req:
        return 'ok', f'Required for {prog["name"]}: {req["label"]}.'
    if te and (code in te['also_eligible'] or (subject == te['subject']
               and course_level(code) // 100 * 100 in te['levels'] and code not in te['excluded'])):
        team = code in te['team_project']
        return 'ok', (f'Eligible as a {prog["name"]} technical elective'
                      + (' and on the team project list.' if team else '.'))
    if prog.get('school_subject') == subject:
        label = prog.get(
            'school_label',
            f'{prog["school_subject"]} credit hours'
        )
        return 'ok', (
            f'Counts toward the {prog["school_hours"]} '
            f'{label} requirement for {prog["name"]}, '
            'subject to applicable credit and degree-audit rules.'
        )
    return 'unknown', (f'{code} isn’t a listed requirement for {prog["name"]} here; it may count '
                       'as an elective. Confirm with your academic advisor.')


def progress(student):
    records = db.get_records(student['id'])
    passed = [x for x in records if x['status']
              == 'Completed' and x['grade'] != 'F']
    current = [x for x in records if x['status'] in ('Enrolled', 'Registered')]
    return passed, current


# ---- Goals --------------------------------------------------------------------

def match_goal(goal):
    """Team-defined profile for the goal the student typed, or None."""
    if not goal:
        return None
    text = goal.lower()
    best, score = None, 0
    for key, p in _goals().items():
        hits = sum(1 for a in p['aliases'] if re.search(
            rf'\b{re.escape(a.strip())}\b', text))
        if hits > score:
            best, score = key, hits
    return best


def goal_fit(profile_key, code, c=None):
    """(score, matched keywords, quoted sentence) from the official title and description."""
    p = _goals()[profile_key]
    if c is None:
        _, c = any_explorer(code)
    cat = db.get_course(code)
    title = (c or {}).get('title') or (cat or {}).get('title') or ''
    desc = (c or {}).get('description') or ''
    body = f'{title}. {desc}'.lower()
    hits = [k for k in p['keywords'] if k in body]
    quote = None
    if hits:
        for s in re.split(r'(?<=[.!?])\s+', f'{title}. {desc}'):
            if hits[0] in s.lower():
                quote = s.strip()
                break
    return len(hits), hits, quote


def fit_label(score):
    return 'Strong fit' if score >= 2 else 'Some fit' if score == 1 else 'No direct match'


def goal_check(r, profile_key, code, c=None, cite=()):
    score, hits, quote = goal_fit(profile_key, code, c)
    label = _goals()[profile_key]['label']
    if score:
        r.check('ok' if score >= 2 else 'info', f'{code}: {fit_label(score).lower()} for {label}',
                f'The official description mentions {", ".join(hits[:4])}: “{quote}”', list(
                    cite),
                blocks=False)
    else:
        r.check('info', f'{code}: no direct match for {label}',
                f'The official title and description of {code} don’t mention the topics '
                f'linked to {label}. It may still be useful; ask your advisor.', list(
                    cite),
                blocks=False)
    return score


def goal_note(r):
    r.check('info', 'How goal matching works',
            'Career goals are matched with team-defined topic lists, using only words in '
            'the official course descriptions. This is guidance, not academic advising.',
            blocks=False, where=('Your academic advisor', None))


# ---- Time clashes -------------------------------------------------------------

def overlaps(a, b):
    if a['start_min'] is None or b['start_min'] is None:
        return False
    if a['pot'] and b['pot'] and '1' not in (a['pot'], b['pot']) and a['pot'] != b['pot']:
        return False  # first 8 weeks vs second 8 weeks
    if not set(a['days']) & set(b['days']):
        return False
    return a['start_min'] < b['end_min'] and b['start_min'] < a['end_min']


def eligible_sections(student, c):
    level = student['level']
    out = []
    for s in c['sections']:
        note = s['restriction'] or ''
        if s['type'] and SKIP_TYPES.match(s['type']):
            continue
        if s['status'] not in (None, 'A'):
            continue
        if level == 'UG' and 'Restricted to Graduate' in note:
            continue
        if level == 'GR' and 'Restricted to Undergrad' in note:
            continue
        if re.search(r'City Scholars|Online|PHD:|CAS:', note.split('Not intended')[0]):
            continue
        if student['program'] == 'CS_MCS' and 'Not intended for MCS' in note:
            continue
        out.append(s)
    return out


def components(student, c):
    """A course's alternatives. Sections are linked by the first letter of the
    section code (lecture AL1 with lab AYA; online MLU on its own), so each
    letter group is one way to take the course and needs one section of every
    type in that group. Returns [group: [type: [section: [meetings]]]], with
    in-person groups first."""
    by_crn = {}
    for s in eligible_sections(student, c):
        by_crn.setdefault(s['crn'], []).append(s)
    groups = {}
    for meetings in by_crn.values():
        letter = (meetings[0]['section'] or '?')[:1]
        groups.setdefault(letter, {}).setdefault(
            meetings[0]['type'], []).append(meetings)

    def timed(g): return any(
        m['start_min'] is not None for t in g.values() for sec in t for m in sec)
    ordered = sorted(groups.values(), key=lambda g: not timed(g))
    return [[g[t] for t in sorted(g)] for g in ordered]


def find_schedule(student, courses):
    """Choose one section per type per course with no time clash.
    Returns (choice dict code -> meetings, steps) or (None, steps)."""
    options = {}
    for code, c in courses.items():
        comps = components(student, c)
        options[code] = comps or [[]]
    order = sorted(options, key=lambda k: sum(len(t)
                   for g in options[k] for t in g))
    steps = 0

    def place(i, chosen):
        nonlocal steps
        if i == len(order):
            return dict(chosen)
        code = order[i]
        for group in options[code]:
            for combo in itertools.product(*group) if group else [()]:
                steps += 1
                if steps > SEARCH_LIMIT:
                    return None
                meetings = [m for sec in combo for m in sec]
                if any(overlaps(a, b) for a, b in itertools.combinations(meetings, 2)):
                    continue
                if any(overlaps(a, b) for a in meetings for v in chosen.values() for b in v):
                    continue
                chosen[code] = meetings
                found = place(i + 1, chosen)
                if found:
                    return found
                del chosen[code]
        return None

    return place(0, {}), steps


def clash_pairs(student, courses):
    pairs = []
    for a, b in itertools.combinations(sorted(courses), 2):
        found, _ = find_schedule(student, {a: courses[a], b: courses[b]})
        if not found:
            pairs.append((a, b))
    return pairs


def meeting_view(code, m):
    return {'code': code, 'crn': m['crn'], 'section': m['section'], 'type': m['type_name'] or m['type'],
            'days': m['days'], 'start': m['start'], 'end': m['end'],
            'start_min': m['start_min'], 'end_min': m['end_min'], 'pot': m['pot'],
            'location': ' '.join(x for x in (m['room'], m['building']) if x and x != 'n.a.') or None}


def when(m):
    if m['start_min'] is None:
        return 'arranged / online'
    return f'{"".join(DAY_NAMES.get(d, d)[:2] for d in m["days"])} {m["start"]}–{m["end"]}'


# ---- Registration plan --------------------------------------------------------

def plan(student, entities, on, term):
    wanted = list(dict.fromkeys(entities.get('course_codes') or []))
    if not wanted:
        return blocked('Which courses? List them, for example “Check CS 411, CS 425 and '
                       'CS 441 for Spring 2027”.')
    if len(wanted) > 8:
        return blocked('Please check at most 8 courses at a time.')
    info = rules.term_info(term)
    if not info:
        return blocked(f'Course information for {term} isn’t available.')
    if not term_courses(term):
        loaded = ', '.join(_sections()['terms'])
        return blocked(f'Section times for {term} aren’t available here. Plans can be '
                       f'checked for {loaded}.')

    r = Report()
    prog = db.get_program(student['program'])
    r.program(student['program'], prog)
    pkey = f'program:{student["program"]}'
    passed, current = progress(student)
    passed_codes = {x['code'] for x in passed}
    in_progress = {x['code'] for x in current if x['term'] != term}
    already = {x['code']: x for x in db.get_term_courses(student['id'], term)}
    plan_codes = list(dict.fromkeys(list(already) + wanted))

    explorer_data, offered_keys = {}, {}
    for code in plan_codes:
        c = explorer(term, code)
        if c:
            explorer_data[code] = c
            offered_keys[code] = cite_explorer(r, term, c)

    # 1. Offered this term
    missing = [x for x in wanted if x not in explorer_data]
    for code in missing:
        r.check('block', f'{code} isn’t offered in {term}',
                f'{code} has no {term} sections on Course Explorer.',
                where=('Course Explorer', rules.section_url(term, code)))

    # 2. Holds
    holds = db.get_active_holds(student['id'])
    for h in holds:
        r.check('block', f'Registration hold: {h["type"]}',
                f'{h["detail"]} Holds stop registration until the office that placed them '
                'removes them.', where=('The office that placed the hold', None))

    # 3. Already on record
    for code in wanted:
        if code in passed_codes:
            r.check('warn', f'You already completed {code}',
                    'Repeating a passed course usually doesn’t earn credit again. Check with your '
                    'advisor first.', blocks=False, where=('Your academic advisor', None))
        elif code in in_progress:
            now = next(
                x for x in current if x['code'] == code and x['term'] != term)
            r.check('warn', f'You’re taking {code} now',
                    f'{code} is on your {now["term"]} schedule ({now["status"]}). If you pass it, '
                    'repeating it usually doesn’t earn credit again.', blocks=False)
        if code in already:
            r.check('info', f'{code} is already on your {term} schedule',
                    f'Status: {already[code]["status"]}.', blocks=False)

    # 4. Content overlap: "credit is not given for both"
    record_codes = passed_codes | in_progress
    seen = set()
    for code in plan_codes:
        c = explorer_data.get(code)
        if not c:
            continue
        for kind in ('not_both', 'same_as'):
            rel = c.get(kind)
            if not rel:
                continue
            for other in rel['codes']:
                pair = tuple(sorted((code, other)))
                if pair in seen:
                    continue
                if other in plan_codes or other in record_codes:
                    seen.add(pair)
                    where = 'also in this plan' if other in plan_codes else 'already on your record'
                    title = (f'{code} and {other} overlap' if kind == 'not_both'
                             else f'{code} and {other} are the same course')
                    r.check('warn', title, f'{other} is {where}. Course Explorer: “{rel["quote"]}”',
                            [offered_keys[code]], blocks=False)

    # 5. Prerequisites
    have = passed_codes | in_progress
    for code in wanted:
        text, origin = prerequisite_text(code)
        if not text:
            continue
        state, unmet = prerequisite_status(
            text, have, concurrent=set(plan_codes))
        cite = [r.course(db.get_course(code))] if origin == 'catalog' else (
            [offered_keys[code]] if code in offered_keys else [])
        if state == 'met':
            r.check('ok', f'{code} prerequisites',
                    f'Met by your record: {text}', cite, blocks=False)
        elif state == 'unmet' and student['level'] == 'UG':
            r.check('warn', f'{code} prerequisites not met',
                    f'Not found on your record: {"; ".join(unmet)}. Catalog: {text}', cite,
                    blocks=False, where=('Course Explorer', rules.section_url(term, code)))
        else:
            r.check('unknown', f'Check {code} prerequisites',
                    (f'Not all of these are on your record here: {text}'
                     + (' Earlier degrees aren’t in this record, so courses taken before your '
                        'program may already cover them.' if student['level'] == 'GR' else '')),
                    cite, blocks=False, where=('Course Explorer', rules.section_url(term, code)))

    # 6. Time clashes
    schedule = []
    timed = {k: v for k, v in explorer_data.items()}
    untimed = [x for x in already if x not in explorer_data]
    if untimed:
        r.check('unknown', 'Some registered courses aren’t in the time check',
                f'Section times are loaded for CS, IS, CSE and TE only, so '
                f'{", ".join(untimed)} can’t be checked for clashes here.', blocks=False,
                where=('Course Explorer', rules.COURSE_EXPLORER))
    if timed:
        choice, steps = find_schedule(student, timed)
        if choice is None and steps > SEARCH_LIMIT:
            r.check('unknown', 'Time clashes not fully checked',
                    'There are too many section combinations to check here. Build the schedule '
                    'on Course Explorer.', blocks=False,
                    where=('Course Explorer', rules.COURSE_EXPLORER))
        elif choice is None:
            pairs = clash_pairs(student, timed)
            text = ('; '.join(f'{a} and {b}' for a, b in pairs) if pairs else
                    'the combination of these courses')
            r.check('block', 'Time clash: no section combination fits',
                    f'Every open section combination overlaps for {text}. Remove one course or '
                    'choose another term.', [offered_keys[c]
                                             for p in pairs for c in p],
                    where=('Course Explorer', rules.COURSE_EXPLORER))
        else:
            for code in plan_codes:
                for m in choice.get(code, []):
                    schedule.append(meeting_view(code, m))
            picked = '; '.join(
                f'{code} {", ".join(sorted({m["section"] + " " + when(m) for m in choice.get(code, [])}))}'
                for code in plan_codes if choice.get(code))
            r.check('ok', 'No time clashes',
                    f'One clash-free combination of open sections: {picked}.',
                    list(offered_keys.values()), blocks=False)
            r.check('unknown', 'Seats and section links aren’t checked',
                    'Open seats, waitlists and some section pairings (lecture with a specific '
                    'discussion) are only shown on Course Explorer.', blocks=False,
                    where=('Course Explorer', rules.COURSE_EXPLORER))

    # 7. Hours, F-1/J-1 minimum and tuition range
    lo = hi = 0
    for code in plan_codes:
        if code in already:
            lo += already[code]['credits']
            hi += already[code]['credits']
            continue
        a, b = credits_of(code, explorer_data.get(code))
        lo, hi = lo + (a or 0), hi + (b or 0)
    hours = f'{lo}' if lo == hi else f'{lo}–{hi}'
    r.metric(f'Credit hours in this {term} plan', hours)
    if rules.full_term(term):
        minimum = r.fact('isss_full_time')['values'][student['level']]
        if student['visa'] in rules.VISAS:
            if lo >= minimum:
                r.check('ok', f'{student["visa"]} full-time minimum',
                        f'{hours} hours meets the {minimum}-hour minimum.', [
                            'isss_full_time'],
                        blocks=False)
            else:
                r.check('warn', f'Below the {student["visa"]} full-time minimum',
                        f'{hours} hours is below the {minimum}-hour minimum for '
                        f'{rules.LEVEL_WORD[student["level"]]} students. Add courses or talk to '
                        'ISSS first.', ['isss_full_time'], blocks=False,
                        where=('ISSS', rules.ISSS_URL))
        ranges = r.fact('tuition_ranges')['values']
        rng = rules.tuition_range(lo, ranges)
        if rng:
            r.metric('Tuition range', rng['name']
                     if isinstance(rng, dict) else rng)

    # 8. Degree contribution and hours left
    new_hours = sum((credits_of(x, explorer_data.get(x))[0] or 0) for x in wanted
                    if x not in already and x not in passed_codes)
    done_hours = sum(x['credits'] for x in passed)
    now_hours = sum(x['credits'] for x in current)
    left = max(0, prog['total_hours'] - done_hours - now_hours - new_hours)
    r.metric(
        f'Hours left toward {prog["name"]} after this plan (of {prog["total_hours"]})', left)
    contributions = []
    for code in wanted:
        level, text = degree_role(student, prog, code)
        contributions.append(
            {'code': code, 'counts': level == 'ok', 'text': text})
        r.check(level, f'{code} toward your degree', text, [pkey] if level == 'ok' else [],
                blocks=False)

    # 9. Goal fit (optional)
    profile = match_goal(entities.get('goal'))
    if profile:
        for code in wanted:
            goal_check(r, profile, code, explorer_data.get(code),
                       [offered_keys[code]] if code in offered_keys else [])
        goal_note(r)

    term_label = f'{", ".join(wanted)} ({term})'
    blocking = [c for c in r.checks if c['blocks']]
    summary = (f'This {term} plan can’t be registered as it stands: '
               f'{len(blocking)} blocking issue(s).' if blocking else
               f'This {term} plan has no blocking issues. Review the warnings, then save it.')
    out = r.result(summary, f'Save registration plan: {term_label}')
    out['schedule'] = schedule
    out['plan'] = {'term': term, 'courses': plan_codes, 'requested': wanted,
                   'already_registered': list(already), 'hours': hours,
                   'contributions': contributions,
                   'goal': _goals()[profile]['label'] if profile else None}
    return out


# ---- Course fit: degree contribution, unlocks and goal ----------------------

def course_fit(student, entities, term):
    code = entities.get('course_code')
    profile = match_goal(entities.get('goal'))
    if entities.get('goal') and not profile:
        labels = ', '.join(p['label'] for p in _goals().values())
        return blocked(f'“{entities["goal"]}” doesn’t match a goal this portal can map yet. '
                       f'Try one of: {labels}.')
    if not code:
        if not profile:
            return blocked('Name a course or a goal, for example “How does CS 441 help me '
                           'become an ML engineer?” or “What should I take next spring for '
                           'data science?”.')
        return recommend(student, profile, term)

    term_found, c = any_explorer(code)
    cat = db.get_course(code)
    if not c and not cat:
        return blocked(f'{code} isn’t in the course data available here.')
    r = Report()
    prog = db.get_program(student['program'])
    r.program(student['program'], prog)
    pkey = f'program:{student["program"]}'
    cites = [cite_explorer(r, term_found, c)] if c else []
    if cat:
        cites.append(r.course(cat))
    title = (c or cat)['title']
    a, b = credits_of(code, c)
    r.metric('Course', f'{code} · {title}')
    r.metric('Credit hours', f'{a}' if a == b else f'{a}–{b}')

    passed, current = progress(student)
    record = rules.record_status(student['id']).get(code)
    if record:
        r.check('info', 'Your record', f'{record}.', blocks=False)

    level, text = degree_role(student, prog, code)
    r.check(level, 'Counts toward your degree', text, [
            pkey] if level == 'ok' else [], blocks=False)
    done_hours = sum(x['credits'] for x in passed)
    now_hours = sum(x['credits'] for x in current)
    add = 0 if record else (a or 0)
    left = max(0, prog['total_hours'] - done_hours - now_hours - add)
    r.metric(
        f'Hours left toward {prog["name"]} after it (of {prog["total_hours"]})', left)

    opens = unlocks(code)
    if opens:
        shown = ', '.join(opens[:10]) + (' …' if len(opens) > 10 else '')
        r.check('info', 'What it unlocks',
                f'{len(opens)} catalog course(s) list {code} as a prerequisite: {shown}.',
                cites[-1:], blocks=False)

    text_p, origin = prerequisite_text(code)
    if text_p:
        have = {x['code'] for x in passed} | {x['code'] for x in current}
        state, unmet = prerequisite_status(text_p, have)
        lvl = {'met': 'ok', 'unmet': 'warn' if student['level'] == 'UG' else 'unknown'}.get(
            state, 'unknown')
        r.check(lvl, 'Prerequisites',
                {'met': f'Met by your record: {text_p}',
                 'unmet': f'Not found on your record: {"; ".join(unmet)}. Catalog: {text_p}'}.get(
                    state, f'Check these against your record: {text_p}'), cites[-1:], blocks=False)

    offered = [t for t in _sections()['terms'] if explorer(t, code)]
    r.metric('Offered', ', '.join(offered) or 'Not on the loaded schedules')

    if profile:
        goal_check(r, profile, code, c, cites[:1])
        goal_note(r)
    summary = f'How {code} {title} fits your degree' + (
        f' and your goal ({_goals()[profile]["label"]}).' if profile else '.')
    out = r.result(summary, None, status='info')
    out['fit'] = {'code': code, 'counts': level == 'ok', 'unlocks': opens,
                  'goal': _goals()[profile]['label'] if profile else None}
    return out


def recommend(student, profile, term):
    """Courses offered in `term` that fit the goal, count toward the degree and
    are not already on the student's record."""
    if not term_courses(term):
        loaded = ', '.join(_sections()['terms'])
        return blocked(f'Course Explorer data for {term} isn’t available here. Try {loaded}.')
    r = Report()
    prog = db.get_program(student['program'])
    r.program(student['program'], prog)
    passed, current = progress(student)
    have = {x['code'] for x in passed} | {x['code'] for x in current}
    rows = []
    for code, c in term_courses(term).items():
        if code in have or not eligible_sections(student, c):
            continue
        lvl = course_level(code)
        if (student['level'] == 'UG' and lvl >= 500) or (student['level'] == 'GR' and lvl < 400):
            continue
        score, hits, quote = goal_fit(profile, code, c)
        if not score:
            continue
        counts, why = degree_role(student, prog, code)
        text, _ = prerequisite_text(code)
        state, unmet = prerequisite_status(text, have)
        rows.append({'code': code, 'title': c['title'], 'fit': fit_label(score), 'score': score,
                     'matched': hits[:4], 'quote': quote, 'counts': counts == 'ok', 'degree': why,
                     'prerequisites': state, 'url': c['url']})
    rows.sort(
        key=lambda x: (-x['counts'], x['prerequisites'] != 'met', -x['score'], x['code']))
    rows = rows[:10]
    label = _goals()[profile]['label']
    r.metric('Goal', label)
    r.metric('Term', term)
    r.metric('Suggestions', len(rows))
    r.check('info', 'How these were chosen',
            f'Offered in {term} on Course Explorer, not already on your record, and the official '
            f'description mentions {label} topics. Listed first: courses that count toward your '
            'degree and whose prerequisites your record meets.', blocks=False)
    goal_note(r)
    for x in rows:
        x['source'] = cite_explorer(r, term, term_courses(term)[x['code']])
    out = r.result(
        f'{len(rows)} {term} course(s) that fit {label}.', None, status='info')
    out['recommendations'] = rows
    return out
