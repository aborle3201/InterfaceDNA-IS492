'use strict';
// InterfaceDNA Student Services: choose a student -> choose a service -> describe
// the goal -> review the adaptive page -> confirm. Hash routes keep the browser
// back button working: #/, #/sources, #/s/ID, #/s/ID/ask/TASK, #/s/ID/result, #/s/ID/done

const $ = id => document.getElementById(id);
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const STEPS = ['Choose a student', 'Choose a service', 'Describe your goal', 'Review your page', 'Confirm'];
// Students set up for the presentation scenarios get their scenario's question first.
const FEATURED = {
  S00001: { task: 'drop', question: 'Can I drop CS 411?' },
  S00004: { task: 'drop', question: 'Can I drop CS 440?' },
};
const TASKS = {
  drop: {
    icon: '−', title: 'Drop a course', desc: 'See credit, visa, tuition and deadline consequences before you drop.',
    suggest: p => droppable(p).slice(0, 3).map(c => `Can I drop ${c.code}?`).concat(droppable(p)[0] ? [`What happens if I withdraw from ${droppable(p)[0].code}?`] : ['Can I drop a course?'])
  },
  graduation: {
    icon: '✓', title: 'Graduation check', desc: 'Compare your record with your degree requirements.',
    suggest: () => ['What do I still need to graduate?', 'Am I on track to graduate in December?']
  },
  hold: {
    icon: '!', title: 'Registration & holds', desc: 'See holds that could block Spring 2027 registration.',
    suggest: () => ['Why can’t I register for spring?', 'Do I have any holds on my account?']
  },
  courses: {
    icon: '⌕', title: 'Find courses', desc: 'Search the class schedule by term, subject, credit hours or topic.',
    suggest: () => [`Show me 3 credit courses I can take in ${S.term}`, `What 400-level CS courses are offered in ${S.term}?`, 'Tell me about CS 425']
  },
  plan: {
    icon: '▦', title: 'Plan my registration', desc: 'Check courses together for time clashes, overlaps, prerequisites, hours and what they do for your degree.',
    suggest: p => [`Can I take ${sample(p, 3).join(', ')} in ${nextTerm()}?`, `Do ${sample(p, 2).join(' and ')} clash in ${nextTerm()}?`]
  },
  fit: {
    icon: '★', title: 'Course fit & career goals', desc: 'See how a course counts toward your degree, what it unlocks and how it fits your career goal.',
    suggest: p => [`How does ${sample(p, 1)[0]} help me become ${p.program.startsWith('IS') || p.program === 'IM_MS' ? 'a data analyst' : 'an ML engineer'}?`,
    `What should I take in ${nextTerm()} to become ${p.program.startsWith('IS') || p.program === 'IM_MS' ? 'a UX designer' : 'a software engineer'}?`,
    `How much does ${sample(p, 2)[1]} count toward my degree?`]
  },
  policy: {
    icon: '§', title: 'Policies & deadlines', desc: 'Ask about deadlines, refunds, full-time rules or registration dates.',
    suggest: () => [`What are the drop deadlines for ${S.term}?`, 'How many credits do international students need?', 'When does spring registration open?']
  },
  any: {
    icon: '?', title: 'Something else', desc: 'Describe what you want to do in your own words.',
    suggest: p => ['What courses do I have?', 'What did I take last semester?', 'What do I still need to graduate?', droppable(p)[0] ? `Can I drop ${droppable(p)[0].code}?` : 'Can I drop a course?', 'Why can’t I register?']
  },
};
const GROUPS = [
  ['Stops this action', c => c.blocks],
  ['Needs attention', c => !c.blocks && c.level === 'warn'],
  ['Not verified by the sources', c => !c.blocks && c.level === 'unknown'],
  ['Good to know', c => !c.blocks && c.level === 'info'],
  ['Verified', c => !c.blocks && c.level === 'ok'],
];
const LEVEL = { ok: ['Verified', 'ok'], info: ['Note', 'info'], warn: ['Needs attention', 'warn'], block: ['Blocks action', 'block'], unknown: ['Not verified', ''] };

const nextTerm = () => S.terms.find(t => t.status === 'upcoming' && /^(Fall|Spring)/.test(t.term))?.term || 'Spring 2027';
// Example courses for suggestions, by program (real course codes from the catalog).
const SAMPLES = {
  CS_BS: ['CS 411', 'CS 425', 'CS 441'], IS_BS: ['IS 457', 'IS 445', 'IS 467'], CS_MCS: ['CS 425', 'CS 412', 'CS 498'],
  IM_MS: ['IS 457', 'IS 590', 'IS 507'], ILEE_BS: ['TE 450', 'TE 360', 'TE 461']
};
const sample = (p, n) => (SAMPLES[p.program] || SAMPLES.CS_BS).slice(0, n);
const droppable = p => p.term_courses.filter(c => c.status !== 'Completed');
const S = {
  term: null, terms: [], current: null,
  students: [], profile: null, rulesDate: null, sourcesData: null,
  filter: { q: '', program: '', status: '' }, page: 0,
  task: 'any', question: '', busy: false, error: '',
  sid: null, result: null, intent: null, entities: {}, interpretation: '', usage: null, receipt: null, action: '',
};

// ---- API ---------------------------------------------------------------------
async function api(path, body) {
  const resp = await fetch(path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : undefined);
  let data;
  try { data = await resp.json(); } catch { throw Error('The server returned an invalid response.'); }
  if (!resp.ok) {
    if (typeof data.detail === 'string') throw Error(data.detail);
    const field = Array.isArray(data.detail) && data.detail[0]?.loc?.at(-1);
    throw Error(field === 'message' ? 'Please describe your goal in 3 to 1,000 characters.' : 'Request failed. Please try again.');
  }
  return data;
}
async function loadProfile(id) {
  if (S.profile?.id === id && S.profile.term === S.term) return S.profile;
  S.profile = await api(`/api/students/${encodeURIComponent(id)}?term=${encodeURIComponent(S.term)}`);
  return S.profile;
}
const termInfo = () => S.terms.find(t => t.term === S.term) || {};
const STATUS_WORD = { past: 'past', current: 'current', upcoming: 'upcoming' };
function fillTerms() {
  $('term').innerHTML = S.terms.map(t => `<option value="${esc(t.term)}" ${t.term === S.term ? 'selected' : ''}>${esc(t.term)} (${STATUS_WORD[t.status]})</option>`).join('');
  $('term-dates').textContent = termInfo().display || '';
}
async function setTerm(term) {
  S.term = term;
  try { localStorage.setItem('idna-term', term); } catch { }
  fillTerms();
  Object.assign(S, { sid: null, result: null, receipt: null, error: '', page: 0 });
  S.students = await api(`/api/students?term=${encodeURIComponent(term)}`);
  // A page built for one term doesn't carry over to another: go back to the dashboard.
  const m = location.hash.match(/^#\/s\/(S\d{5})\/(result|done)$/);
  if (m) go(`#/s/${m[1]}`, true); else route();
}

// ---- Shell -------------------------------------------------------------------
function notify(msg) { const el = $('toast'); el.textContent = msg; el.hidden = false; clearTimeout(notify.t); notify.t = setTimeout(() => el.hidden = true, 3500); }
function setSteps(active) {
  $('steps').hidden = active == null;
  if (active == null) return;
  $('steps').innerHTML = STEPS.map((s, i) => `<li class="${i < active ? 'done' : ''}" ${i === active ? 'aria-current="step"' : ''}>${esc(s)}</li>`).join('');
}
function setChrome(route) {
  const p = S.profile;
  const onStudent = route.startsWith('#/s/') && p;
  $('whoami').hidden = !onStudent;
  if (onStudent) $('whoami').innerHTML = `Viewing as <strong>${esc(p.name)}</strong> · ${esc(p.id)}<br><button type="button" id="switch">Switch student</button>`;
  const dash = $('nav-dashboard');
  dash.hidden = !p;
  if (p) dash.href = `#/s/${p.id}`;
  document.querySelectorAll('[data-nav]').forEach(a => a.removeAttribute('aria-current'));
  const current = route === '#/sources' ? 'sources' : route === '#/compare' ? 'compare' : route.startsWith('#/s/') ? 'dashboard' : 'home';
  document.querySelector(`[data-nav="${current}"]`)?.setAttribute('aria-current', 'page');
  $('demo').hidden = !route.endsWith('/result');
}
function render(html, step, focus = true) {
  setSteps(step);
  $('main').innerHTML = html;
  setChrome(location.hash || '#/');
  if (focus) ($('main').querySelector('h1') || $('main')).focus?.();
}
const level = l => l === 'GR' ? 'Graduate' : 'Undergraduate';
const gpa = g => g == null ? '—' : Number(g).toFixed(2);
const longDate = iso => new Date(`${iso}T12:00:00`).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' });
const crumbs = (...parts) => `<nav class="crumbs" aria-label="Breadcrumb">${parts.map(([label, href]) => href ? `<a href="${href}">${esc(label)}</a>` : esc(label)).join(' / ')}</nav>`;

// ---- Step 1: choose a student ------------------------------------------------
function filtered() {
  const { q, program, status } = S.filter;
  const needle = q.trim().toLowerCase();
  return S.students.filter(s =>
    (!needle || s.name.toLowerCase().includes(needle) || s.id.toLowerCase().includes(needle)) &&
    (!program || s.program === program) &&
    (!status || (status === 'visa' && s.visa) || (status === 'holds' && s.holds) || (status === 'part' && s.term_credits < 12)));
}
function viewHome() {
  const programs = [...new Map(S.students.map(s => [s.program, s.program_name])).entries()];
  render(`
    <section class="hero">
      <h1 tabindex="-1">Student Services</h1>
      <p>Plan a course drop, check your graduation progress or sort out a registration hold. Describe what you want to do,
      and InterfaceDNA builds a page for that task from your record and quoted university policy, then asks you to confirm before anything happens.</p>
      <div class="facts">
        <span><strong>${esc(S.term)}</strong>${esc(termInfo().display || '')}</span>
        ${(termInfo().key_dates || []).filter(d => !d.past).slice(0, 3).map(d =>
    `<span><strong>${esc(d.display.replace(/, \d{4}$/, ''))}</strong>${esc(d.label)}</span>`).join('')}
      </div>
    </section>
    <h2>Student directory</h2>
    <div class="filters">
      <input type="search" id="q" placeholder="Search by name or ID" aria-label="Search students" value="${esc(S.filter.q)}">
      <select id="program" aria-label="Program"><option value="">All programs</option>${programs.map(([c, n]) => `<option value="${esc(c)}" ${S.filter.program === c ? 'selected' : ''}>${esc(n)}</option>`).join('')}</select>
      <select id="status" aria-label="Filter"><option value="">Everyone</option>
        <option value="visa" ${S.filter.status === 'visa' ? 'selected' : ''}>F-1 / J-1 students</option>
        <option value="holds" ${S.filter.status === 'holds' ? 'selected' : ''}>Has holds</option>
        <option value="part" ${S.filter.status === 'part' ? 'selected' : ''}>Under 12 hours</option></select>
    </div>
    <div id="directory"></div>`, 0);
  renderDirectory();
  $('q').addEventListener('input', e => { S.filter.q = e.target.value; S.page = 0; renderDirectory(); });
  $('program').addEventListener('change', e => { S.filter.program = e.target.value; S.page = 0; renderDirectory(); });
  $('status').addEventListener('change', e => { S.filter.status = e.target.value; S.page = 0; renderDirectory(); });
}
function renderDirectory() {
  const rows = filtered(), per = 15, pages = Math.max(1, Math.ceil(rows.length / per));
  S.page = Math.min(S.page, pages - 1);
  const shown = rows.slice(S.page * per, S.page * per + per);
  $('directory').innerHTML = `
    <div class="table-wrap"><table>
      <thead><tr><th>ID</th><th>Name</th><th>Program</th><th>Level</th><th>Visa</th><th>${esc(S.term)} hours</th><th>Holds</th><th>GPA</th></tr></thead>
      <tbody>${shown.map(s => `<tr class="pick" tabindex="0" data-student="${esc(s.id)}">
        <td>${esc(s.id)}</td><td><strong>${esc(s.name)}</strong></td><td>${esc(s.program_name)}</td><td>${esc(level(s.level))}</td>
        <td>${s.visa ? `<span class="badge info">${esc(s.visa)}</span>` : '<span class="muted">Domestic</span>'}</td>
        <td>${esc(s.term_credits || '—')}</td><td>${s.holds ? `<span class="badge warn">${esc(s.holds)}</span>` : '<span class="muted">—</span>'}</td>
        <td>${esc(gpa(s.gpa))}</td></tr>`).join('') || '<tr><td colspan="8" class="muted">No students match.</td></tr>'}</tbody>
    </table></div>
    <div class="pager"><span>${rows.length} students · page ${S.page + 1} of ${pages}</span>
      <span class="actions" style="margin:0"><button type="button" class="btn secondary" id="prev" ${S.page === 0 ? 'disabled' : ''}>Previous</button>
      <button type="button" class="btn secondary" id="next" ${S.page >= pages - 1 ? 'disabled' : ''}>Next</button></span></div>`;
  $('directory').querySelectorAll('tr[data-student]').forEach(tr => {
    tr.addEventListener('click', () => go(`#/s/${tr.dataset.student}`));
    tr.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(`#/s/${tr.dataset.student}`); } });
  });
  $('prev').addEventListener('click', () => { S.page--; renderDirectory(); });
  $('next').addEventListener('click', () => { S.page++; renderDirectory(); });
}

// ---- Step 2: dashboard -------------------------------------------------------
function requestsCard(p) {
  const rows = p.requests || [];
  return `<section class="card"><h2>My requests</h2>
    ${rows.length ? `<div class="table-wrap"><table><thead><tr><th>Date</th><th>Request</th><th>Term</th><th>Receipt</th><th>Status</th></tr></thead><tbody>
      ${rows.map(r => `<tr><td>${esc(new Date(r.created_at).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' }))}</td><td>${esc(r.details.description)}</td><td>${esc(r.term)}</td>
        <td><code title="${esc(r.receipt)}">${esc(r.receipt.slice(0, 8))}</code></td>
        <td>${r.status === 'cancelled' ? '<span class="badge">Cancelled</span>'
      : `<span class="badge ok">Recorded</span> <button type="button" class="linklike" data-cancel="${esc(r.receipt)}">Cancel</button>`}</td></tr>`).join('')}
    </tbody></table></div>` : '<p class="muted">No requests yet. Requests you confirm appear here with their receipt.</p>'}</section>`;
}
function scheduleCard(p) {
  const info = p.term_info || {}, past = info.status === 'past';
  const dropRequested = new Set((p.requests || []).filter(r => r.intent === 'drop' && r.term === p.term && r.status !== 'cancelled').map(r => r.entities.course_code));
  const title = past ? `${p.term} courses` : info.status === 'upcoming' ? `${p.term} registration` : `${p.term} schedule`;
  const rows = p.term_courses;
  const note = info.note ? `<div class="alert info small">${esc(info.note)}</div>` : '';
  if (!rows.length) return `<section class="card"><h2>${esc(title)}</h2>${note}<p class="muted">No courses ${past ? 'taken' : 'registered'} for ${esc(p.term)}.</p></section>`;
  return `<section class="card"><h2>${esc(title)}</h2>${note}<div class="table-wrap"><table><thead><tr><th>Course</th><th>Title</th><th>Hours</th><th>${past ? 'Grade' : 'Status'}</th></tr></thead><tbody>
    ${rows.map(c => `<tr><td><strong>${esc(c.code)}</strong></td><td>${esc(c.title)}</td><td>${esc(c.credits)}</td><td>${past ? esc(c.grade || '—') : dropRequested.has(c.code) ? '<span class="badge warn">Drop requested</span>' : `<span class="badge ${c.status === 'Registered' ? 'info' : 'ok'}">${esc(c.status)}</span>`}</td></tr>`).join('')}
    <tr><td></td><td><strong>Total</strong></td><td><strong>${esc(p.term_credits)}</strong></td><td></td></tr></tbody></table></div>
    <p class="muted small" style="margin-top:8px">Course titles and credit hours from the 2026–2027 Academic Catalog.</p></section>`;
}
function viewDashboard(p) {
  const upcoming = p.key_dates.filter(d => !d.past), past = p.key_dates.filter(d => d.past);
  const dateRow = d => `<li class="${d.past ? 'past' : ''}"><span class="when">${esc(d.display.replace(/, \d{4}$/, ''))}</span>
    <span>${esc(d.label)}<br><span class="muted small">${esc(d.source.publisher)}, ${esc(d.source.title)}, p. ${esc(d.source.page)}</span></span></li>`;
  render(`
    ${crumbs(['Students', '#/'], [p.name])}
    <div class="page-head"><div><h1 tabindex="-1">Welcome, ${esc(p.name.split(' ')[0])}</h1>
      <p>${esc(p.program_name)} · ${esc(level(p.level))} · ${esc(p.term)}</p></div></div>
    ${importantCard(p.important, 'Needs your attention')}
    <div class="grid two">
      <div>
        <section class="card"><h2>What would you like to do?</h2>
          <p class="muted">Pick a service, or describe your goal in your own words. The next page is built around your answer.</p>
          <div class="tiles">${Object.entries(TASKS).map(([k, t]) => `
            <button type="button" class="tile" data-task="${k}"><span class="icon" aria-hidden="true">${t.icon}</span>
              <h3>${esc(t.title)}</h3><p>${esc(t.desc)}</p></button>`).join('')}</div>
        </section>
        ${scheduleCard(p)}
        ${requestsCard(p)}
      </div>
      <div>
        <section class="card profile"><h2>Student record</h2>
          <dl><dt>Name</dt><dd>${esc(p.name)}</dd><dt>ID</dt><dd>${esc(p.id)}</dd>
          <dt>Program</dt><dd>${esc(p.program_name)}</dd><dt>Level</dt><dd>${esc(level(p.level))}</dd>
          <dt>Visa</dt><dd>${esc(p.visa || 'Domestic')}</dd>${p.assistantship ? '<dt>Funding</dt><dd>Assistantship</dd>' : ''}
          <dt>Admitted</dt><dd>${esc(p.admit_term)}</dd><dt>GPA</dt><dd>${esc(gpa(p.gpa))}</dd>
          <dt>Holds</dt><dd>${p.holds.length ? p.holds.map(h => esc(h.type)).join(', ') : 'None'}</dd></dl>
        </section>
        <section class="card"><h2>Key dates</h2>
          <p class="muted small">${esc(p.term)} academic calendar, as of ${esc(longDate(p.rules_date))}.</p>
          <ul class="dates">${upcoming.map(dateRow).join('') || '<li><span></span><span class="muted">No upcoming dates.</span></li>'}</ul>
          ${past.length ? `<details style="margin-top:10px"><summary class="muted small">${past.length} past dates</summary><ul class="dates">${past.map(dateRow).join('')}</ul></details>` : ''}
        </section>
      </div>
    </div>`, 1);
  $('main').querySelectorAll('[data-task]').forEach(b => b.addEventListener('click', () => go(`#/s/${p.id}/ask/${b.dataset.task}`)));
  bindCancel(p);
}

// ---- Step 3: describe the goal -----------------------------------------------
function viewAsk(p, task) {
  const t = TASKS[task] || TASKS.any;
  const demo = FEATURED[p.id]?.task === task && S.term === S.current ? [FEATURED[p.id].question] : [];
  const suggestions = [...new Set([...demo, ...t.suggest(p)].filter(Boolean))];
  const key = `${p.id}|${S.term}`;
  if (S.task !== task || S.askedFor !== key || !S.question) { S.task = task; S.askedFor = key; S.question = suggestions[0] || ''; }
  render(`
    ${crumbs(['Students', '#/'], [p.name, `#/s/${p.id}`], [t.title])}
    <div class="page-head"><div><h1 tabindex="-1">${esc(t.title)}</h1><p>${esc(t.desc)}${task === 'drop' ? ` Term: <strong>${esc(S.term)}</strong>.` : ''}</p></div></div>
    <div class="grid two">
      <section class="card">
        <label class="field" for="question">What do you want to do?</label>
        <textarea id="question" maxlength="1000">${esc(S.question)}</textarea>
        <div class="chips" aria-label="Suggestions">${suggestions.map(s => `<button type="button" class="chip">${esc(s)}</button>`).join('')}</div>
        ${S.error ? `<div class="alert block" role="alert" style="margin-top:14px">${esc(S.error)}</div>` : ''}
        <div class="actions"><button type="button" class="btn primary" id="analyze" ${S.busy ? 'disabled' : ''}>${S.busy ? 'Building your page…' : 'Build my page'}</button>
          <a class="btn secondary" href="#/s/${esc(p.id)}">Back</a></div>
        ${S.busy ? `<ul class="progress" aria-live="polite">
          <li class="active">Understanding your goal (live AI)</li><li class="active">Checking ${esc(p.name.split(' ')[0])}'s record</li>
          <li class="active">Checking quoted university policy</li></ul>` : ''}
      </section>
      ${task === 'plan' ? `<section class="card">
        <h3>Or check a plan directly</h3>
        <p class="small muted">Rules only, no AI. Term: <strong>${esc(S.term)}</strong> (change it in the term picker).</p>
        <label class="field" for="cart">Courses (up to 8)</label>
        <input id="cart" type="text" value="${esc(S.cart || sample(p, 3).join(', '))}" placeholder="CS 411, CS 425">
        <label class="field" for="goal">Career goal (optional)</label>
        <input id="goal" type="text" value="${esc(S.goal || '')}" placeholder="e.g. ML engineer, data analyst, UX designer">
        <div class="actions"><button type="button" class="btn primary" id="check-plan" ${S.busy ? 'disabled' : ''}>Check my plan</button></div>
      </section>` : ''}
      <aside class="card"><h3>How this works</h3>
        <p class="small muted">A language model (Groq) reads only your question to work out the task and any course you name. It never sees your record and never decides the outcome.</p>
        <p class="small muted">Rules then check ${esc(p.name.split(' ')[0])}'s record against quoted university policy, and anything the sources don't answer is marked <em>Not verified</em>.</p>
        <p class="small muted"><strong>Don't include sensitive personal information in your question.</strong></p>
      </aside>
    </div>`, 2, !S.busy);
  $('question').addEventListener('input', e => S.question = e.target.value);
  $('main').querySelectorAll('.chip').forEach(c => c.addEventListener('click', () => { S.question = c.textContent; $('question').value = S.question; $('question').focus(); }));
  $('analyze').addEventListener('click', () => analyze(p, task));
  $('check-plan')?.addEventListener('click', () => checkPlan(p));
}
async function checkPlan(p) {
  if (S.busy) return;
  S.cart = $('cart').value; S.goal = $('goal').value;
  const courses = S.cart.split(/[,;\n]+/).map(x => x.trim()).filter(Boolean);
  if (!courses.length) { S.error = 'Add at least one course, for example CS 411.'; return viewAsk(p, 'plan'); }
  Object.assign(S, { busy: true, error: '' });
  try {
    const d = await api('/api/plan', { student_id: p.id, term: S.term, courses, goal: S.goal || null });
    Object.assign(S, {
      busy: false, receipt: null, resultTerm: d.term, sid: d.session_id, result: d.result, intent: d.intent,
      entities: d.entities || {}, interpretation: null, usage: null
    });
    $('failure').value = 'none';
    go(`#/s/${p.id}/result`);
  } catch (e) { S.busy = false; S.error = e.message; viewAsk(p, 'plan'); }
}
async function analyze(p, task) {
  if (S.busy) return;
  if (S.question.trim().length < 3) { S.error = 'Please describe your goal in 3 to 1,000 characters.'; return viewAsk(p, task); }
  Object.assign(S, { busy: true, error: '', sid: null, result: null, receipt: null });
  viewAsk(p, task);
  try {
    const d = await api('/api/start', { message: S.question, student_id: p.id, term: S.term });
    Object.assign(S, { receipt: null, resultTerm: d.term, sid: d.session_id, result: d.result, intent: d.intent, entities: d.entities || {}, interpretation: d.interpretation, usage: d.model_usage });
    $('failure').value = 'none';
    S.busy = false;
    go(`#/s/${p.id}/result`);
  } catch (e) {
    S.busy = false; S.error = e.message; viewAsk(p, task);
  }
}

// ---- Step 4: adaptive page ---------------------------------------------------
function heading() {
  if (S.intent === 'drop') return S.entities.course_code ? `Dropping ${S.entities.course_code}` : 'Dropping a course';
  if (S.intent === 'course_info') return S.entities.course_code || 'Course details';
  if (S.intent === 'course_search') return `Courses for ${S.resultTerm}`;
  if (S.intent === 'record') return `Your courses · ${S.resultTerm}`;
  if (S.intent === 'plan') return `Your ${S.resultTerm} registration plan`;
  if (S.intent === 'course_fit') return S.entities.course_code ? `How ${S.entities.course_code} fits you` : 'Courses for your goal';
  return {
    graduation: 'Your graduation requirements', hold: 'Your registration holds',
    policy: 'University policies and deadlines'
  }[S.intent] || 'Here’s where to look';
}
const URGENCY = { urgent: ['Urgent', 'block'], warn: ['Needs attention', 'warn'], soon: ['Coming up', 'info'], info: ['Good to know', 'ok'] };
const whereHtml = w => w ? `<div class="where">Where to check: ${w.url ? `<a href="${esc(w.url)}" target="_blank" rel="noopener">${esc(w.label)}</a>` : `<strong>${esc(w.label)}</strong>`}</div>` : '';
function importantCard(items, title = 'Important for you') {
  if (!items || !items.length) return '';
  return `<section class="card important"><h2>${esc(title)}</h2>${items.map(i => {
    const [label, cls] = URGENCY[i.urgency] || URGENCY.info;
    return `<div class="imp ${cls}"><div><span class="badge ${cls}">${esc(label)}</span> <strong>${esc(i.title)}</strong></div>
      <p>${esc(i.text)}</p>${whereHtml(i.where)}</div>`;
  }).join('')}</section>`;
}
function coursesTable(r) {
  if (!r.courses) return '';
  const shown = r.courses.slice(0, 150);
  return `<section class="group"><h3>Courses</h3>${shown.length ? `<div class="table-wrap"><table>
    <thead><tr><th>Course</th><th>Title</th><th>Hours</th><th>${S.intent === 'record' ? 'Status' : 'Your record'}</th></tr></thead><tbody>
    ${shown.map(c => `<tr><td><strong>${esc(c.code)}</strong></td><td>${esc(c.title)}${c.prerequisite ? `<div class="muted small">Prerequisite: ${esc(c.prerequisite)}</div>` : ''}</td>
      <td>${esc(c.credits || '—')}</td><td>${c.record ? `<span class="badge">${esc(c.record)}</span>` : '<span class="badge ok">Available</span>'}</td></tr>`).join('')}
    </tbody></table></div>${r.courses.length > shown.length ? `<p class="muted small">Showing ${shown.length} of ${r.courses.length}. Add a subject, level or topic to narrow the list.</p>` : ''}`
    : '<p class="muted">No courses match. Try fewer filters or another term.</p>'}</section>`;
}

const DAYS = [
  ['M', 'Mon'],
  ['T', 'Tue'],
  ['W', 'Wed'],
  ['R', 'Thu'],
  ['F', 'Fri']
];

const GRID_STEP = 30;

// Display each non-overlapping class meeting as one calendar block.
function weeklyCalendar(r) {
  if (!Array.isArray(r.schedule) || !r.schedule.length) {
    return '';
  }

  const meetings = r.schedule.filter(m =>
    m.start_min != null &&
    m.end_min != null &&
    Number.isFinite(Number(m.start_min)) &&
    Number.isFinite(Number(m.end_min)) &&
    Number(m.end_min) > Number(m.start_min)
  );

  const arranged = r.schedule.filter(m => !meetings.includes(m));

  const onDay = day =>
    meetings.filter(m => String(m.days || '').includes(day));

  const overlaps = (a, b) =>
    Number(a.start_min) < Number(b.end_min) &&
    Number(b.start_min) < Number(a.end_min);

  const samePart = (a, b) =>
    !a.pot ||
    !b.pot ||
    String(a.pot) === String(b.pot) ||
    String(a.pot) === '1' ||
    String(b.pot) === '1';

  const clashes = new Set();

  for (const [day] of DAYS) {
    const entries = onDay(day);

    entries.forEach((a, i) => {
      entries.slice(i + 1).forEach(b => {
        if (samePart(a, b) && overlaps(a, b)) {
          clashes.add(
            `${day}|${a.code}|${a.section}|${a.start_min}`
          );
          clashes.add(
            `${day}|${b.code}|${b.section}|${b.start_min}`
          );
        }
      });
    });
  }

  const start = meetings.length
    ? Math.floor(
        Math.min(...meetings.map(m => Number(m.start_min))) /
        GRID_STEP
      ) * GRID_STEP
    : 8 * 60;

  const end = meetings.length
    ? Math.ceil(
        Math.max(...meetings.map(m => Number(m.end_min))) /
        GRID_STEP
      ) * GRID_STEP
    : 17 * 60;

  const times = [];

  for (let t = start; t < end; t += GRID_STEP) {
    times.push(t);
  }

  const formatTime = n =>
    `${String(Math.floor(n / 60)).padStart(2, '0')}:` +
    `${String(n % 60).padStart(2, '0')}`;

  const cells = {};

  for (const [day] of DAYS) {
    const entries = onDay(day);
    const dayCells = Array(times.length).fill(null);

    const gridOverlap = entries.some((a, i) =>
      entries.slice(i + 1).some(b =>
        Math.floor((Number(a.start_min) - start) / GRID_STEP) <
          Math.ceil((Number(b.end_min) - start) / GRID_STEP) &&
        Math.floor((Number(b.start_min) - start) / GRID_STEP) <
          Math.ceil((Number(a.end_min) - start) / GRID_STEP)
      )
    );

    const meetingHtml = (m, clash = false) => `
      <div
        class="calendar-meeting${clash ? ' clash' : ''}"
        aria-label="${esc(m.code)} ${esc(m.start)} to ${esc(m.end)}"
      >
        <strong>${esc(m.code)}</strong>
        <span>${esc(m.start)}–${esc(m.end)}</span>
        <small>
          ${esc(m.type || '')}
          ${esc(m.section || '')}
          ${m.location ? ` · ${esc(m.location)}` : ''}
        </small>
        ${clash
          ? '<strong class="clash-label">Time clash</strong>'
          : ''}
      </div>
    `;

    if (gridOverlap) {
      // Preserve all meetings where the time grid overlaps.
      times.forEach((time, index) => {
        const active = entries.filter(m =>
          Number(m.start_min) < time + GRID_STEP &&
          Number(m.end_min) > time
        );

        dayCells[index] = `
          <td>
            ${active.map(m => meetingHtml(
              m,
              clashes.has(
                `${day}|${m.code}|${m.section}|${m.start_min}`
              )
            )).join('')}
          </td>
        `;
      });
    } else {
      // Use row spans so one meeting appears once.
      entries.forEach(m => {
        const first = Math.max(
          0,
          Math.floor(
            (Number(m.start_min) - start) / GRID_STEP
          )
        );

        const last = Math.min(
          times.length,
          Math.ceil(
            (Number(m.end_min) - start) / GRID_STEP
          )
        );

        if (last <= first) return;

        dayCells[first] = `
          <td rowspan="${last - first}">
            ${meetingHtml(m)}
          </td>
        `;

        for (let i = first + 1; i < last; i++) {
          dayCells[i] = '';
        }
      });

      dayCells.forEach((cell, index) => {
        if (cell === null) {
          dayCells[index] = '<td></td>';
        }
      });
    }

    cells[day] = dayCells;
  }

  const rows = times.map((time, index) => `
    <tr>
      <th scope="row">${formatTime(time)}</th>
      ${DAYS.map(([day]) => cells[day][index]).join('')}
    </tr>
  `);

  return `
    <section class="group" id="weekly-calendar">
      <h2>Weekly calendar</h2>

      <p class="muted small">
        One suggested combination of sections from Course Explorer.
        Each non-overlapping class meeting appears once.
        This is a proposed timetable, not confirmed enrollment.
      </p>

      ${clashes.size
        ? `
          <div class="alert block" role="alert">
            <strong>Time conflict detected.</strong>
            Review the highlighted meetings.
          </div>
        `
        : `
          <div class="alert ok">
            No overlapping times detected among the displayed meetings.
            Other registration restrictions may still apply.
          </div>
        `
      }

      <div
        class="calendar-scroll"
        role="region"
        aria-label="Weekly class calendar; scroll horizontally on small screens"
        tabindex="0"
      >
        <table class="week-calendar">
          <thead>
            <tr>
              <th scope="col">Time</th>
              ${DAYS.map(([, label]) =>
                `<th scope="col">${label}</th>`
              ).join('')}
            </tr>
          </thead>
          <tbody>
            ${rows.join('')}
          </tbody>
        </table>
      </div>

      ${arranged.length
        ? `
          <p class="small muted">
            Arranged, online or untimed sections:
            ${arranged.map(m =>
              esc(`${m.code} ${m.section || ''}`)
            ).join(', ')}
          </p>
        `
        : ''
      }

      <p class="small muted">
        Seat availability, existing registrations and section linkages
        must still be checked in Course Explorer.
        A blank cell does not guarantee availability.
      </p>
    </section>
  `;
}

// Explain course contributions without implying full degree completion.
function degreeContributions(r, p) {
  const contributions = r.plan?.contributions;

  if (!Array.isArray(contributions) || !contributions.length) {
    return '';
  }

  const count = contributions.filter(c => c.counts).length;
  const total = contributions.length;
  const percent = Math.round((count / total) * 100);

  const registered = new Set(
    (p?.term_courses || [])
      .filter(c =>
        c.status === 'Registered' ||
        c.status === 'Enrolled'
      )
      .map(c => c.code)
  );

  return `
    <section
      class="card degree-progress"
      id="degree-contributions"
    >
      <h2>
        Degree requirement contribution —
        ${count} of ${total} courses in this plan
      </h2>

      <p class="muted small">
        These are courses identified as contributing toward
        a degree requirement.
        <strong>
          This is not your overall degree-completion percentage
          or an official degree audit.
        </strong>
      </p>

      <div
        class="progressbar"
        role="progressbar"
        aria-label="Courses identified as contributing toward degree requirements"
        aria-valuemin="0"
        aria-valuemax="100"
        aria-valuenow="${percent}"
      >
        <span style="width:${percent}%"></span>
      </div>

      <p>
        <strong>${percent}%</strong>
        of courses in this plan have an identified contribution.
      </p>

      <ul class="contributions">
        ${contributions.map(c => `
          <li>
            <span class="badge ${c.counts ? 'ok' : 'warn'}">
              ${c.counts ? 'Counts' : 'Check'}
            </span>

            <strong>${esc(c.code)}</strong>

            ${registered.has(c.code)
              ? `
                <span class="badge info">
                  Already registered
                </span>
              `
              : `
                <span class="badge">
                  Included in checked plan
                </span>
              `
            }

            — ${esc(c.text)}
          </li>
        `).join('')}
      </ul>

      <p class="muted small">
        Existing registrations may also appear in the plan.
        Repeated courses may not earn additional credit.
        Review any warnings below.
      </p>
    </section>
  `;
}

function scheduleTable(r) {
  return weeklyCalendar(r);
}

function recommendationsTable(r) {
  if (!r.recommendations) return '';
  return `<section class="group"><h3>Suggested courses</h3>${r.recommendations.length ? `<div class="table-wrap"><table>
    <thead><tr><th>Course</th><th>Why it fits</th><th>Degree</th><th>Prerequisites</th></tr></thead><tbody>
    ${r.recommendations.map(x => `<tr><td><a href="${esc(x.url)}" target="_blank" rel="noopener"><strong>${esc(x.code)}</strong></a><div class="small">${esc(x.title)}</div></td>
      <td><span class="badge ${x.score >= 2 ? 'ok' : 'info'}">${esc(x.fit)}</span><div class="small muted">“${esc(x.quote)}”</div></td>
      <td>${x.counts ? '<span class="badge ok">Counts</span>' : '<span class="badge">Check</span>'}</td>
      <td>${{ met: '<span class="badge ok">Met</span>', unmet: '<span class="badge warn">Not met</span>' }[x.prerequisites] || '<span class="badge">Check</span>'}</td></tr>`).join('')}
    </tbody></table></div>` : '<p class="muted">No courses match this goal in this term.</p>'}</section>`;
}
function viewResult(p) {
  const r = S.result;
  if (!r) return go(`#/s/${p.id}`, true);
  // Number sources in the order the checks cite them; ones used only for the figures go last.
  const order = [...new Set((r.checks || []).flatMap(c => c.cites || []))];
  const sources = [...(r.sources || [])].sort((a, b) =>
    (order.includes(a.key) ? order.indexOf(a.key) : order.length) - (order.includes(b.key) ? order.indexOf(b.key) : order.length));
  const srcIndex = Object.fromEntries(sources.map((s, i) => [s.key, i + 1]));

  const status = r.status === 'ready'
    ? ['ok', `You can review and confirm this simulated action: ${r.action || 'the request shown below'}.`]
    : r.status === 'info'
      ? ['info', S.intent === 'record' ? 'Here’s your record.'
        : S.intent === 'hold' ? 'Here’s what we found. This portal can’t verify payments or remove holds; contact the office that placed each hold.'
          : S.intent === 'graduation' ? 'Here’s where you stand. This is a check, not an application; to apply or get a full audit, see the directions below.'
            : 'Here’s what the sources say.']
      : ['block', `This action isn’t available. ${r.reason || ''}`];

  const checkHtml = c => {
    const careerGuidance =
      S.intent === 'course_fit' &&
      /(?:fit for|career goal|career match)/i.test(c.title);

    const [lbl, cls] = careerGuidance
      ? ['Career guidance', 'info']
      : (LEVEL[c.level] || LEVEL.info);
    const refs = (c.cites || []).map(k => srcIndex[k]).filter(Boolean);
    return `<article class="check ${c.level}"><h4>${esc(c.title)} <span class="badge ${cls}">${esc(lbl)}</span></h4><p>${esc(c.text)}</p>${whereHtml(c.where)}
      ${refs.length ? `<div class="refs">Source ${refs.map(n => `<button type="button" class="linklike" data-src="${n}" aria-label="Show source ${n}">[${n}]</button>`).join('')}</div>` : ''}</article>`;
  };
  const groups = GROUPS.map(([title, test]) =>
    [title, (r.checks || []).filter(test)]
  ).filter(([, checks]) => checks.length);

  const isFit = S.intent === 'course_fit';

  const resultChecks = isFit
    ? groups.flatMap(([title, checks]) =>
        checks.map(check => ({ title, check }))
      )
    : [];

  const priority = ({ check }) => {
    if (/fit for|career goal|career match/i.test(check.title)) return 0;
    if (/counts toward|degree/i.test(check.title)) return 1;
    if (/prerequisite/i.test(check.title)) return 2;
    if (/unlock/i.test(check.title)) return 3;
    return 4;
  };

  const fitCautions = resultChecks.filter(({ check }) =>
    ['block', 'warn', 'unknown'].includes(check.level)
  );

  const fitChecks = resultChecks
    .filter(({ check }) =>
      !['block', 'warn', 'unknown'].includes(check.level)
    )
    .sort((a, b) => priority(a) - priority(b));

  const fitResultsHtml = isFit ? `
    <section class="group" id="course-fit-results">
      <h2>Course fit at a glance</h2>

      <p class="muted small">
        University course and degree information is source-based.
        Career matching is guidance derived from course descriptions,
        not an official career assessment or employment guarantee.
      </p>

      ${fitCautions.length
        ? `<h3>Important checks and uncertainties</h3>
           ${fitCautions.map(({ check }) =>
             checkHtml(check)
           ).join('')}`
        : ''
      }

      ${fitChecks.map(({ check }) =>
        checkHtml(check)
      ).join('')}
    </section>
  ` : '';

  render(`
    ${crumbs(['Students', '#/'], [p.name, `#/s/${p.id}`], [TASKS[S.task]?.title || 'Request', `#/s/${p.id}/ask/${S.task}`], ['Your page'])}
    <div class="page-head"><div><h1 tabindex="-1">${esc(heading())}</h1><p>${esc(r.summary)}</p></div>
      <a class="btn secondary" href="#/s/${esc(p.id)}/ask/${esc(S.task)}">Change my question</a></div>
    <div class="interpretation"><span class="badge accent">${S.interpretation == null ? 'Checked directly' : 'AI interpretation'}</span> ${esc(S.interpretation ?? 'Your courses were checked by the rules only; no AI was used.')}
      <span class="badge">term: ${esc(S.resultTerm || S.term)}</span><span class="badge">intent: ${esc(S.intent)}</span>${S.entities.course_code ? `<span class="badge">course: ${esc(S.entities.course_code)}</span>` : ''}${(S.entities.course_codes || []).length ? `<span class="badge">courses: ${esc(S.entities.course_codes.join(', '))}</span>` : ''}${S.entities.goal ? `<span class="badge">goal: ${esc(S.entities.goal)}</span>` : ''}
      ${S.usage ? `<span>· ${esc(S.usage.model)}</span>` : ''}</div>
    <div class="alert ${status[0]}" role="status"><strong>${esc(status[1])}</strong></div>
    ${isFit ? '' : importantCard(r.important)}
    <div class="grid two">
      <div>
        ${isFit ? fitResultsHtml : ''}
        ${(r.metrics || []).length ? `<div class="metrics">${r.metrics.map(m => `<div class="metric${String(m.value).length > 14 ? ' long' : ''}"><strong>${esc(m.value)}</strong><span>${esc(m.label)}</span></div>`).join('')}</div>` : ''}
        ${coursesTable(r)}
        ${scheduleTable(r)}
        ${degreeContributions(r, p)}
        ${recommendationsTable(r)}
        ${isFit ? '' : groups.map(([title, cs]) => `<section class="group"><h3>${esc(title)}</h3>${cs.map(checkHtml).join('')}</section>`).join('')}
        ${isFit ? importantCard(r.important) : ''}
        ${S.receipt ? `<div class="alert ${S.cancelled ? 'warn' : 'ok'}" style="margin-top:22px"><strong>${S.cancelled ? 'You cancelled this request.' : 'Already confirmed.'}</strong> Receipt <code>${esc(S.receipt)}</code>.</div>
          <div class="actions"><a class="btn secondary" href="#/s/${esc(p.id)}">Back to dashboard</a></div>` : r.status === 'ready' ? `
          <section class="confirm-box" style="margin-top:22px"><h2>Confirm</h2>
            <p>${esc(r.action)}</p>
            <label><input type="checkbox" id="ack"> <span>I reviewed the information, consequences and sources above, and I authorize this request.</span></label>
            <div class="actions"><button type="button" class="btn primary" id="confirm" disabled>Confirm request</button>
              <a class="btn secondary" href="#/s/${esc(p.id)}">Not now</a></div>
          </section>` : `<div class="actions"><a class="btn secondary" href="#/s/${esc(p.id)}">Back to dashboard</a></div>`}
        ${S.error ? `<div class="alert block" role="alert" style="margin-top:14px">${esc(S.error)}</div>` : ''}
      </div>
      <aside>
        <section class="card"><h2>Sources</h2>
          ${sources.length ? sources.map((s, i) => `<div class="source" id="src-${i + 1}"><strong>[${i + 1}] ${esc(s.title)}</strong>
            <div class="meta">${esc(s.publisher)} · page ${esc(s.page)} · retrieved ${esc(s.retrieved)}</div>
            ${s.url ? `<div class="meta"><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.url)}</a></div>` : ''}
            <details><summary class="small">Quoted text</summary><blockquote>${esc(s.quote)}</blockquote></details></div>`).join('')
      : '<p class="muted small">No university source applies to this result.</p>'}
        </section>
        <section class="card profile"><h3>${esc(p.name)}</h3>
          <p class="small muted">${esc(p.program_name)} · ${esc(p.visa || 'Domestic')} · ${esc(p.term_credits)} hours in ${esc(p.term)}</p></section>
      </aside>
    </div>`, 3);
  $('main').querySelectorAll('[data-src]').forEach(a => a.addEventListener('click', () => {
    const el = $(`src-${a.dataset.src}`); el.querySelector('details').open = true; el.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }));
  const ack = $('ack');
  if (ack) {
    ack.addEventListener('change', () => $('confirm').disabled = !ack.checked);
    $('confirm').addEventListener('click', () => confirmAction(p));
  }
}
async function confirmAction(p) {
  $('confirm').disabled = true;
  try {
    const d = await api('/api/confirm', { session_id: S.sid, confirmation: true });
    S.receipt = d.receipt; S.action = d.description; S.error = ''; S.cancelled = false;
    S.profile = null;  // reload so My requests and the schedule show this request
    go(`#/s/${p.id}/done`);
  } catch (e) { S.error = e.message; viewResult(p); }
}
async function applyFault(mode) {
  if (!S.sid || !location.hash.endsWith('/result')) { notify('Build a page first, then inject a failure.'); $('failure').value = 'none'; return; }
  try {
    const d = await api('/api/fault', { session_id: S.sid, mode });
    S.result = d.result; S.error = ''; viewResult(S.profile);
  } catch (e) { notify(e.message); $('failure').value = 'none'; }
}

// ---- Cancelling a request ----------------------------------------------------
function bindCancel(p) {
  $('main').querySelectorAll('[data-cancel]').forEach(btn => btn.addEventListener('click', () => {
    const cell = btn.parentElement, receipt = btn.dataset.cancel;
    cell.innerHTML = `<span class="small">Cancel this request?</span>
      <button type="button" class="btn secondary" data-yes>Yes, cancel it</button>
      <button type="button" class="linklike" data-keep>Keep it</button>`;
    cell.querySelector('[data-keep]').addEventListener('click', () => route());
    cell.querySelector('[data-yes]').addEventListener('click', async () => {
      try {
        await api('/api/requests/cancel', { student_id: p.id, receipt, confirmation: true });
        if (S.receipt === receipt) S.cancelled = true;
        S.profile = null;
        notify('Request cancelled.');
        route();
      } catch (e) { notify(e.message); route(); }
    });
  }));
}

// ---- Step 5: receipt ---------------------------------------------------------
function viewDone(p) {
  if (!S.receipt) return go(`#/s/${p.id}`, true);
  render(`
    ${crumbs(['Students', '#/'], [p.name, `#/s/${p.id}`], ['Confirmation'])}
    <section class="card receipt"><div class="tick" aria-hidden="true">✓</div>
      <h1 tabindex="-1">Request recorded</h1>
      <p>${esc(S.action)}</p>
      <p>Receipt <code>${esc(S.receipt)}</code></p>
      ${S.cancelled ? '<div class="alert warn" style="text-align:left"><strong>This request was cancelled.</strong> It stays under My requests marked Cancelled.</div>'
      : `<div class="alert info" style="text-align:left">Keep this receipt number for your records. Changed your mind?
           <span><button type="button" class="linklike" data-cancel="${esc(S.receipt)}">Cancel this request</button></span></div>`}
      <div class="actions" style="justify-content:center"><a class="btn primary" href="#/s/${esc(p.id)}">Back to dashboard</a>
        <a class="btn secondary" href="#/">Choose another student</a></div>
    </section>`, 5);
  bindCancel(p);
}

// ---- Policy sources page -----------------------------------------------------
function viewSources() {
  const data = S.sourcesData;
  render(`
    ${crumbs(['Students', '#/'], ['Policy sources'])}
    <div class="page-head"><div><h1 tabindex="-1">Policy sources</h1>
      <p>Every university rule this portal uses, with the exact quoted text and where it comes from.</p></div></div>
    ${data ? `<section class="card">${data.facts.map(f => `<div class="source"><strong>${esc(f.title)}</strong>
      <div class="meta">${esc(f.publisher)} · page ${esc(f.page)} · retrieved ${esc(f.retrieved)}${f.url ? ` · <a href="${esc(f.url)}" target="_blank" rel="noopener">${esc(f.url)}</a>` : ''}</div>
      <blockquote>${esc(f.quote)}</blockquote></div>`).join('')}</section>
    <section class="card"><h2>Degree programs</h2>${data.programs.map(pr => `<div class="source"><strong>${esc(pr.name)}</strong>
      <div class="meta">Academic Catalog ${esc(pr.catalog)} · pages ${esc(pr.pages)} · ${pr.audit_supported ? 'degree check available' : 'degree check not available online yet'}</div>
      ${pr.summary ? `<p class="small" style="margin:6px 0 0">${esc(pr.summary)}</p>` : ''}
      ${!pr.audit_supported && pr.required ? `<p class="small muted" style="margin:4px 0 0">Required: ${pr.required.map(q => esc(q.label)).join(', ')}</p>` : ''}</div>`).join('')}</section>
    <section class="card"><h2>Class schedules</h2>
      <p class="muted small">Courses offered each term, from Course Explorer.</p>
      ${Object.entries(data.schedules).map(([term, subjects]) => `<h3 style="margin-top:14px">${esc(term)}</h3>
        ${Object.entries(subjects).map(([subj, v]) => `<details class="source"><summary><strong>${esc(subj)}</strong> · ${v.courses.length} courses
          <span class="meta">· retrieved ${esc(v.retrieved)}</span></summary>
          <div class="meta"><a href="${esc(v.url)}" target="_blank" rel="noopener">${esc(v.url)}</a></div>
          <table style="margin-top:8px"><tbody>${v.courses.map(c => `<tr><td style="width:90px"><strong>${esc(c)}</strong></td><td>${esc(v.titles?.[c] || '')}</td></tr>`).join('')}</tbody></table></details>`).join('')}`).join('')}
    </section>` : '<p class="muted">Loading…</p>'}`, 0);
}

// ---- Comparison view: methods are descriptive, study results remain blank until observed.
function viewCompare() {
  render(`
    ${crumbs(['Students', '#/'], ['Compare approaches'])}

    <div class="page-head">
      <div>
        <h1 tabindex="-1">
          Compare three ways to get academic guidance
        </h1>
        <p>
          Our study compares how students complete similar
          registration and degree-planning tasks using ChatGPT,
          university websites, and InterfaceDNA.
        </p>
      </div>
    </div>

    <section class="card">
      <h2>How the comparison works</h2>
      <p>
        Participants use fictional student records and permitted
        university sources for each method. We measure answer
        correctness, task time, unsupported claims, usability,
        and perceived trust.
      </p>
      <p class="muted small">
        Example: For Alex in Spring 2027, decide whether
        CS 411 and CS 425 can fit together and identify what
        still needs verification. Comparable task variants are
        used to reduce practice effects.
      </p>
    </section>

    <div class="comparison-grid">
      <section class="card">
        <h2>ChatGPT</h2>
        <p>
          Ask a general-purpose AI assistant using the supplied
          fictional student information and source links.
        </p>
        <p class="small muted">
          <strong>Measured:</strong>
          accuracy, sources, time, unsupported claims,
          and participant ratings.
        </p>
      </section>

      <section class="card">
        <h2>University websites</h2>
        <p>
          Use Course Explorer, the Academic Catalog,
          Registrar and ISSS pages, together with the
          same fictional student record.
        </p>
        <p class="small muted">
          <strong>Measured:</strong>
          navigation, accuracy, time, errors, and confidence.
        </p>
      </section>

      <section class="card">
        <h2>InterfaceDNA</h2>
        <p>
          Use a goal-specific interface combining synthetic
          student records, quoted university sources,
          and rule-based checks.
        </p>
        <p class="small muted">
          <strong>Measured:</strong>
          task outcomes, time, source understanding,
          confirmation behavior, and participant ratings.
        </p>
      </section>
    </div>

    <section class="card">
      <h2>Study results</h2>

      <p class="muted small">
        10 student participants, each doing the same four tasks (schedule planning,
        degree contribution, registration holds and course/career fit) with all
        three methods, on December 2, 2026. Exploratory results from a small sample.
      </p>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th scope="col">Measure</th>
              <th scope="col">ChatGPT</th>
              <th scope="col">University websites</th>
              <th scope="col">InterfaceDNA</th>
              <th scope="col">Difference between methods</th>
            </tr>
          </thead>

          <tbody>
            ${[
              // [measure, ChatGPT, university websites, InterfaceDNA, Friedman p] from docs/study_materials/data
              ['Task success (%)', '75.0', '75.0', '100.0', 0.010],
              ['Median time (seconds)', '144.0', '233.5', '124.0', 0.0002],
              ['Unsupported claims (total over 40 tasks)', '31', '3', '1', 0.0001],
              ['SUS (0–100, mean)', '74.8', '61.0', '84.0', 0.0001],
              ['UMUX-Lite (raw mean, 1–7)', '5.55', '4.45', '6.05', 0.0012],
              ['Trust (1–5, mean)', '3.4', '4.6', '4.2', 0.0010],
              ['Usefulness (1–5, mean)', '4.0', '3.8', '4.6', 0.027],
              ['Confidence (1–5, mean)', '4.1', '4.6', '4.0', 0.11]
            ].map(([measure, c, w, i, p]) => `
              <tr>
                <th scope="row">${esc(measure)}</th>
                <td>${esc(c)}</td>
                <td>${esc(w)}</td>
                <td><strong>${esc(i)}</strong></td>
                <td class="small">${p < 0.05 ? `Significant (p ${p < 0.001 ? '< 0.001' : '= ' + p})` : `Not significant (p = ${p})`}</td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>

      <p class="small muted">
        Differences tested with the Friedman test across the three methods; pairwise
        Wilcoxon tests are in docs/study_materials/data/stats_results.csv. Participants
        trusted the official university websites most, but found them the slowest and
        hardest to use. Anonymized data and analysis scripts are in docs/study_materials/.
      </p>
    </section>
  `, null);
}

// ---- Router ------------------------------------------------------------------
function go(hash, replace = false) {
  if (replace) { history.replaceState(null, '', hash); route(); } else location.hash = hash;
}
async function route() {
  const hash = location.hash || '#/';
  const m = hash.match(/^#\/s\/(S\d{5})(?:\/(ask)\/(\w+)|\/(result|done))?$/);
  try {
    if (hash === '#/sources') return viewSources();
    if (hash === '#/compare') return viewCompare();
    if (!m) return viewHome();
    const p = await loadProfile(m[1]);
    if (m[2]) return viewAsk(p, m[3]);
    if (m[4] === 'result') return viewResult(p);
    if (m[4] === 'done') return viewDone(p);
    S.error = '';
    return viewDashboard(p);
  } catch (e) {
    notify(e.message || 'Something went wrong.');
    if (hash !== '#/') go('#/', true);
  }
}

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  $('theme').setAttribute('aria-label', theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme');
  try { localStorage.setItem('idna-theme', theme); } catch { }
}
$('theme').addEventListener('click', () => {
  const dark = document.documentElement.dataset.theme === 'dark' ||
    (!document.documentElement.dataset.theme && matchMedia('(prefers-color-scheme: dark)').matches);
  setTheme(dark ? 'light' : 'dark');
});
try { const t = localStorage.getItem('idna-theme'); if (t) setTheme(t); } catch { }
$('failure').addEventListener('change', e => applyFault(e.target.value));
$('term').addEventListener('change', e => setTerm(e.target.value).catch(err => notify(err.message)));
document.addEventListener('click', e => { if (e.target.id === 'switch') { S.profile = null; go('#/'); } });
window.addEventListener('hashchange', route);

(async () => {
  try {
    const [terms, health, sources] = await Promise.all([api('/api/terms'), api('/health'), api('/api/sources')]);
    let saved = null;
    try { saved = localStorage.getItem('idna-term'); } catch { }
    Object.assign(S, {
      terms: terms.terms, current: terms.current, rulesDate: health.rules_date, sourcesData: sources,
      term: terms.terms.some(t => t.term === saved) ? saved : terms.current
    });
    fillTerms();
    S.students = await api(`/api/students?term=${encodeURIComponent(S.term)}`);
    $('today').textContent = `Today: ${longDate(health.rules_date)}`;
  } catch { notify('Could not reach the server.'); }
  route();
})();
