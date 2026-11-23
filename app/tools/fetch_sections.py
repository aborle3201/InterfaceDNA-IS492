"""Fetch sections, meeting times and course descriptions from Course Explorer
(the Registrar's public schedule data) into app/sources/sections.json.

    python tools/fetch_sections.py          (from app/; standard library only)

One request per subject and term (Course Explorer's "cascade" mode returns every
course and section). Kept per course: title, description, credit hours,
cross-listings ("Same as"), "Credit is not given for both" pairs, and per
section: CRN, section, type, part of term, days, start/end time, location and
restrictions. Rerun to refresh; the retrieval date is stored with the data.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import ssl
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date

APP = pathlib.Path(__file__).resolve().parents[1]
OUT = APP / 'sources' / 'sections.json'
API = 'https://courses.illinois.edu/cisapp/explorer/schedule/{year}/{season}/{subject}.xml?mode=cascade'
PAGE = 'https://courses.illinois.edu/schedule/{year}/{season}/{subject}/{number}'
TERMS = ['Fall 2026', 'Spring 2027']
SUBJECTS = ['CS', 'IS', 'CSE', 'TE']
CODE = re.compile(r'\b([A-Z]{2,4})\s?(\d{3})\b')


def fetch(url):
    cafile = os.environ.get('SSL_CERT_FILE') or (
        '/etc/ssl/cert.pem' if os.path.exists('/etc/ssl/cert.pem') else None)
    ctx = ssl.create_default_context(cafile=cafile)
    req = urllib.request.Request(url, headers={'User-Agent': 'InterfaceDNA course data import'})
    with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
        return r.read()


def codes_in(text):
    return [f'{a} {b}' for a, b in CODE.findall(text or '')]


def sentence(text, start):
    """The sentence of `text` that begins with `start` (case-insensitive), or None."""
    m = re.search(re.escape(start) + r'[^.]*\.', text or '', re.I)
    return m[0] if m else None


def minutes(t):
    """'12:30PM' -> 750; None for ARRANGED or missing times."""
    m = re.fullmatch(r'(\d{1,2}):(\d{2})\s*([AP]M)', (t or '').strip())
    if not m:
        return None
    h, mi = int(m[1]) % 12, int(m[2])
    return (h + (12 if m[3] == 'PM' else 0)) * 60 + mi


def text(el, tag):
    x = el.find(tag)
    return x.text.strip() if x is not None and x.text else None


def parse(xml, term):
    season, year = term.split()
    courses = {}
    root = ET.fromstring(xml)
    for c in root.iter('cascadingCourse'):
        code = c.get('id')
        subject, number = code.split()
        desc = text(c, 'description') or ''
        not_both = sentence(desc, 'Credit is not given for')
        same_as = sentence(desc, 'Same as')
        sections = []
        for s in c.iter('detailedSection'):
            restriction = ' '.join(filter(None, [text(s, 'sectionCappArea'), text(s, 'sectionNotes')]))
            for m in s.iter('meeting'):
                t = m.find('type')
                sections.append({
                    'crn': s.get('id'), 'section': text(s, 'sectionNumber'),
                    'type': t.get('code') if t is not None else None,
                    'type_name': t.text if t is not None else None,
                    'pot': text(s, 'partOfTerm'), 'credit_hours': text(s, 'creditHours'),
                    'days': (text(m, 'daysOfTheWeek') or '').replace('n.a.', '').strip(),
                    'start': text(m, 'start'), 'end': text(m, 'end'),
                    'start_min': minutes(text(m, 'start')), 'end_min': minutes(text(m, 'end')),
                    'building': text(m, 'buildingName'), 'room': text(m, 'roomNumber'),
                    'restriction': restriction or None,
                    'status': text(s, 'sectionStatusCode'),
                })
        courses[code] = {
            'code': code, 'title': text(c, 'label'), 'description': desc,
            'credit_hours': text(c, 'creditHours'),
            'not_both': {'quote': not_both,
                         'codes': [x for x in codes_in(not_both) if x != code]} if not_both else None,
            'same_as': {'quote': same_as, 'codes': [x for x in codes_in(same_as) if x != code]}
                       if same_as else None,
            'url': PAGE.format(year=year, season=season.lower(), subject=subject, number=number),
            'sections': sections,
        }
    return courses


def main():
    out = {'_about': 'Sections, meeting times and course descriptions from Course Explorer '
                     '(Office of the Registrar, courses.illinois.edu), fetched by '
                     'tools/fetch_sections.py. Real data; times are local (Central).',
           'retrieved': date.today().isoformat(), 'publisher': 'Office of the Registrar',
           'terms': {}}
    for term in TERMS:
        season, year = term.split()
        out['terms'][term] = {}
        for subject in SUBJECTS:
            url = API.format(year=year, season=season.lower(), subject=subject)
            courses = parse(fetch(url), term)
            out['terms'][term].update(courses)
            print(f'{term} {subject}: {len(courses)} courses, '
                  f'{sum(len(c["sections"]) for c in courses.values())} meetings')
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    print(f'Wrote {OUT.relative_to(APP)}')


if __name__ == '__main__':
    main()
