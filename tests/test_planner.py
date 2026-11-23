"""Registration planner, course-to-degree contribution and goal fit."""
import itertools
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'app'))
import pytest
from fastapi.testclient import TestClient

import db
import planner
import rules
import server

client = TestClient(server.app)
ALEX, MAYA, JORDAN, SAM = 'S00001', 'S00002', 'S00003', 'S00004'
SPRING = 'Spring 2027'


@pytest.fixture(scope='module', autouse=True)
def fresh_db(tmp_path_factory):
    db.DB_PATH = tmp_path_factory.mktemp('plan') / 'test.db'
    db.reset()


@pytest.fixture(autouse=True)
def term_date(monkeypatch):
    monkeypatch.setenv('INTERFACEDNA_TODAY', date(2026, 11, 23).isoformat())


def stub(intent, entities):
    return lambda message: (intent, entities, 'stub', {'model': 'test-stub', 'input_tokens': 1, 'output_tokens': 1})


def titles(r):
    return {c['title']: c['level'] for c in r['checks']}


def single_section_courses(student, subject):
    """Spring courses a student can take in exactly one way, with fixed times."""
    out = {}
    for code, c in planner.term_courses(SPRING).items():
        if not code.startswith(subject + ' ') or db.get_course(code) is None:
            continue
        comps = planner.components(student, c)
        if len(comps) == 1 and all(len(t) == 1 for t in comps[0]):
            meetings = [m for t in comps[0] for sec in t for m in sec]
            if meetings and all(m['start_min'] is not None for m in meetings):
                out[code] = meetings
    return out


def test_prerequisite_reading():
    text = 'CS 125 or CS 128; CS 173 or MATH 213; credit or concurrent enrollment in CS 225.'
    assert planner.prerequisite_status(text, {'CS 128', 'MATH 213', 'CS 225'}) == ('met', [])
    assert planner.prerequisite_status(text, {'CS 128', 'MATH 213'}, concurrent={'CS 225'})[0] == 'met'
    state, unmet = planner.prerequisite_status(text, {'CS 128'})
    assert state == 'unmet' and len(unmet) == 2
    assert planner.prerequisite_status('Junior standing.', set())[0] == 'unknown'
    assert planner.prerequisite_status('CS 447 or consent of instructor.', set())[0] == 'unknown'
    assert planner.prerequisite_status(None, set()) == ('met', [])


def test_time_overlap_rules():
    m = lambda days, s, e, pot='1': {'days': days, 'start_min': s, 'end_min': e, 'pot': pot}
    assert planner.overlaps(m('MW', 600, 675), m('W', 660, 720))
    assert not planner.overlaps(m('MW', 600, 675), m('TR', 600, 675))
    assert not planner.overlaps(m('MW', 600, 675), m('MW', 675, 720))      # back to back
    assert not planner.overlaps(m('MW', 600, 675, 'A'), m('MW', 600, 675, 'B'))  # 8-week halves
    assert not planner.overlaps(m('MW', None, None), m('MW', 600, 675))     # arranged/online


def test_section_data_is_real_course_explorer():
    c = planner.explorer(SPRING, 'CS 225')
    assert c['title'] == 'Data Structures' and c['url'].startswith('https://courses.illinois.edu/')
    assert any(s['start_min'] for s in c['sections'])


def test_plan_ready_with_clash_free_schedule():
    r = rules.evaluate('plan', ALEX, {'course_codes': ['CS 411', 'CS 425']}, term=SPRING)
    t = titles(r)
    assert r['status'] == 'ready' and r['action'].startswith('Save registration plan')
    assert t['No time clashes'] == 'ok'
    assert t['You’re taking CS 411 now'] == 'warn'          # enrolled in Fall 2026
    assert t['F-1 full-time minimum'] == 'ok'
    assert t['CS 425 toward your degree'] == 'ok'
    codes = {m['code'] for m in r['schedule']}
    assert {'CS 411', 'CS 425'} <= codes
    assert r['plan']['already_registered']                   # Alex's Spring registrations are included
    assert any(s['key'].startswith('explorer:Spring 2027:') for s in r['sources'])


def test_plan_detects_unavoidable_time_clash():
    maya = db.get_student(MAYA)
    fixed = single_section_courses(maya, 'IS')
    pair = next(((a, b) for a, b in itertools.combinations(sorted(fixed), 2)
                 if any(planner.overlaps(x, y) for x in fixed[a] for y in fixed[b])), None)
    if pair is None:
        pytest.skip('no single-section IS courses overlap in the current data')
    r = rules.evaluate('plan', MAYA, {'course_codes': list(pair)}, term=SPRING)
    assert r['status'] == 'blocked'
    clash = next(c for c in r['checks'] if c['title'].startswith('Time clash'))
    assert pair[0] in clash['text'] and pair[1] in clash['text']


def test_plan_flags_credit_overlap():
    pair = None
    for code, c in planner.term_courses(SPRING).items():
        for other in ((c['not_both'] or {}).get('codes') or []):
            if other in planner.term_courses(SPRING) and other != code:
                pair = (code, other)
                break
        if pair:
            break
    if pair is None:
        pytest.skip('no "credit is not given for both" pair offered together')
    r = rules.evaluate('plan', MAYA, {'course_codes': list(pair)}, term=SPRING)
    check = next(c for c in r['checks'] if c['title'] == f'{pair[0]} and {pair[1]} overlap'
                 or c['title'] == f'{pair[1]} and {pair[0]} overlap')
    assert check['level'] == 'warn' and 'Credit is not given' in check['text']


def test_plan_blocks_on_holds_and_unoffered_course():
    r = rules.evaluate('plan', JORDAN, {'course_codes': ['CS 233']}, term=SPRING)
    assert r['status'] == 'blocked'
    assert sum(1 for c in r['checks'] if c['title'].startswith('Registration hold')) == 2
    r = rules.evaluate('plan', MAYA, {'course_codes': ['CS 999']}, term=SPRING)
    assert r['status'] == 'blocked' and 'CS 999 isn’t offered in Spring 2027' in titles(r)


def test_plan_needs_courses_and_known_term():
    assert rules.evaluate('plan', MAYA, {'course_codes': []}, term=SPRING)['status'] == 'blocked'
    r = rules.evaluate('plan', MAYA, {'course_codes': ['IS 457']}, term='Summer 2027')
    assert r['status'] == 'blocked' and 'aren’t available' in r['summary']


def test_course_fit_degree_unlocks_and_goal():
    r = rules.evaluate('course_fit', ALEX, {'course_code': 'CS 441', 'goal': 'ML engineer'}, term=SPRING)
    t = titles(r)
    assert r['status'] == 'info'
    assert t['Counts toward your degree'] == 'ok'
    assert t['CS 441: strong fit for Machine learning and AI'] == 'ok'
    assert 'How goal matching works' in t
    fit = next(c for c in r['checks'] if c['title'].startswith('CS 441: strong fit'))
    assert '“' in fit['text']                                 # quotes the official description
    r = rules.evaluate('course_fit', ALEX, {'course_code': 'CS 225'}, term=SPRING)
    assert 'CS 374' in r['fit']['unlocks'] or r['fit']['unlocks']


def test_course_fit_unknown_goal_and_recommendations():
    r = rules.evaluate('course_fit', ALEX, {'goal': 'astronaut'}, term=SPRING)
    assert r['status'] == 'blocked' and 'doesn’t match a goal' in r['summary']
    r = rules.evaluate('course_fit', ALEX, {'goal': 'machine learning'}, term=SPRING)
    recs = r['recommendations']
    have = {x['code'] for x in db.get_records(ALEX)}
    assert recs and not {x['code'] for x in recs} & have
    assert all(x['quote'] for x in recs)


def test_plan_entities_only_use_typed_codes():
    e = server.clean_entities('plan', {'course_codes': ['CS 999'], 'goal': 'astronaut'},
                              'can I take cs411 and CS-425 at 400 level for ML engineer')
    assert e['course_codes'] == ['CS 411', 'CS 425']
    assert 'goal' not in e
    e = server.clean_entities('course_fit', {'course_code': 'CS 441', 'goal': 'ML engineer'},
                              'how does CS 441 help an ML engineer')
    assert e['course_code'] == 'CS 441' and e['goal'] == 'ML engineer'


def test_plan_api_confirm_and_duplicate():
    res = client.post('/api/plan', json={'student_id': MAYA, 'term': SPRING, 'courses': ['IS 457']})
    body = res.json()
    assert res.status_code == 200 and body['intent'] == 'plan' and body['model_usage'] is None
    if body['state'] != 'review':
        pytest.skip('IS 457 plan is not confirmable with current data')
    ok = client.post('/api/confirm', json={'session_id': body['session_id'], 'confirmation': True})
    assert ok.status_code == 200 and ok.json()['description'].startswith('Save registration plan')
    again = client.post('/api/plan', json={'student_id': MAYA, 'term': SPRING, 'courses': ['IS 457']}).json()
    assert again['state'] == 'blocked'
    assert any(c['title'] == 'You already submitted this request' for c in again['result']['checks'])
    assert client.post('/api/plan', json={'student_id': MAYA, 'term': SPRING,
                                          'courses': ['not a code']}).status_code == 422


def test_plan_via_live_route(monkeypatch):
    monkeypatch.setattr(server, 'classify_live', stub('plan', {'course_codes': ['CS 411', 'CS 425'],
                                                               'term': SPRING}))
    body = client.post('/api/start', json={'message': 'Can I take CS 411 and CS 425 in spring 2027?',
                                           'student_id': ALEX}).json()
    assert body['intent'] == 'plan' and body['term'] == SPRING
    assert body['result']['schedule']
