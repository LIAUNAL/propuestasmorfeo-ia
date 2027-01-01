/**
 * judge-final.js: the «Juez final» block of the PDF preview, base and thesis
 * flows.
 *
 * It reads GET /api/judge-final (the last round that scripts/juez_final.py
 * recorded in artefactos/juez/final.json) and shows score, verdict, criteria,
 * summary, strengths, weaknesses, errors, questions, revisions, plan gaps,
 * follow-up, earlier rounds and a notice when the manuscript changed since.
 * The button types the slash command of POST /api/judge-final/run into the
 * terminal. Advisory. Every value is escaped before insertion.
 *
 * Public surface (window.JudgeFinal):
 *   mount(root, { fetch, send }) -> { refresh(), run(), data }
 *   render(data, { pending }) -> HTML of the body (pure)
 * The block has no timer: the fold that holds it calls refresh().
 */
(function () {
  'use strict';

  const tr = (key, vars) => (window.i18n ? window.i18n.t(`panel.judgeFinal.${key}`, vars) : key);
  const VERDICTS = {
    'lista': ['verdictReady', 'ok'],
    'cambios menores': ['verdictMinor', 'ok'],
    'cambios mayores': ['verdictMajor', 'warn'],
    'no lista': ['verdictNotReady', 'bad'],
  };
  const SEVERITY = { mayor: 'major', menor: 'minor' };
  const PLAN = { parcial: 'planPartial', cambiado: 'planChanged', ausente: 'planAbsent' };
  const FOLLOW = { 'resuelta': 'resolved', 'parcial': 'partial', 'no resuelta': 'unresolved', 'descartada': 'dismissed' };
  const ERRORS = { json: 'errorJson', esquema: 'errorSchema' };

  const esc = (v) => String(v == null ? '' : v).replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  })[c]);
  const list = (v) => (Array.isArray(v) ? v : []);
  const label = (map, value) => (map[value] ? tr(map[value]) : value);

  const section = (key, body) => (body ? `<h5 class="jf-h">${esc(tr(key))}</h5>${body}` : '');
  /* Long lists stay folded, with their count, so the PDF under the fold stays at hand. */
  const folded = (key, values, body, open) => (body
    ? `<details class="jf-fold"${open ? ' open' : ''}><summary class="jf-h">${esc(tr(key))} (${list(values).length})</summary>${body}</details>` : '');
  const items = (values, draw) => (list(values).length
    ? `<ul class="jf-list">${list(values).map((v) => `<li>${draw(v || {})}</li>`).join('')}</ul>` : '');
  const quote = (q) => `<small class="jf-quote">${esc(q.seccion)}: «${esc(q.cita)}»</small>`;

  function verdict(value) {
    const [key, tone] = VERDICTS[value] || [null, 'bad'];
    return { text: key ? tr(key) : value, tone };
  }

  function criterion(c) {
    const meta = [tr('level', { n: c.nivel }), tr('weight', { n: c.peso }), c.critico ? tr('critical') : ''];
    return `<details class="jf-criterion"><summary><strong>${esc(c.titulo)}</strong> <small>${esc(meta.filter(Boolean).join(' · '))}</small></summary>
      <span>${esc(c.justificacion)}</span>
      ${c.ausente ? `<small class="jf-quote">${esc(tr('absent'))}</small>` : list(c.evidencia).map(quote).join('')}</details>`;
  }

  function current(round, history, stale) {
    const v = verdict(round.veredicto);
    const meta = [tr('round', { n: round.ronda }), round.fecha, round.confianza ? tr('confidence', { n: round.confianza }) : ''];
    const gaps = list(round.plan).filter((p) => p && p.estado !== 'cumplido');
    return `${stale ? `<p class="jf-notice" role="status">${esc(tr('stale'))}</p>` : ''}
      <div class="jf-head"><span class="jf-score jf-tone--${v.tone}"><strong>${esc(round.puntaje)}</strong><small>/100</small></span>
        <div><p class="jf-verdict">${esc(v.text)}</p><small>${esc(meta.filter(Boolean).join(' · '))}</small></div></div>
      ${section('criteria', items(round.criterios, criterion))}
      ${section('summary', round.resumen ? `<p>${esc(round.resumen)}</p>` : '')}
      ${folded('strengths', round.fortalezas, items(round.fortalezas, esc))}
      ${folded('weaknesses', round.debilidades, items(round.debilidades, esc))}
      ${folded('errors', round.errores, items(round.errores, (e) => `<span>${esc(e.problema)}</span>${quote(e)}
        <small>${esc(tr('verification', { text: e.verificacion }))}</small>`))}
      ${folded('questions', round.preguntas, items(round.preguntas, esc))}
      ${folded('revisions', round.revisiones, items(round.revisiones, (r) => `<strong>${esc(r.id)} · ${esc(label(SEVERITY, r.gravedad))}</strong>
        <span>${esc(r.accion)}</span><small>${esc(r.seccion)} · ${esc(r.agente)}</small>`))}
      ${folded('planGaps', gaps, items(gaps, (p) => `<strong>${esc(label(PLAN, p.estado))}</strong> <span>${esc(p.texto || p.id)}</span>
        <small>${esc(p.nota)}</small>`))}
      ${folded('followUp', round.seguimiento, items(round.seguimiento, (s) => `<strong>${esc(s.id)} · ${esc(label(FOLLOW, s.veredicto))}</strong>
        <span>${esc(s.evidencia)}</span>`))}
      ${folded('history', history, items(list(history).slice().reverse(), (h) => `${esc(tr('round', { n: h.ronda }))} · ${esc(h.fecha)} · ${esc(h.puntaje)}/100 · ${esc(verdict(h.veredicto).text)}`))}`;
  }

  function render(data, options) {
    const d = data || {};
    const pending = !!(options && options.pending);
    const errors = list(d.errores).map((e) => (typeof e === 'string' ? e
      : tr(ERRORS[e.codigo] || 'errorSchema', { file: e.archivo })));
    let html = pending ? `<p class="jf-notice" role="status">${esc(tr('pending'))}</p>` : '';
    if (errors.length) html += `<div class="jf-errors">${errors.map((e) => `<p>${esc(e)}</p>`).join('')}</div>`;
    if (d.evaluacion) html += current(d.evaluacion, d.historial, d.vigente === false);
    else if (!errors.length && !pending) html += `<p class="jf-muted">${esc(tr('empty'))}</p>`;
    return html;
  }

  const STYLE_ID = 'judgeFinalStyles';
  const CSS = `
    .jf { display: flex; flex-direction: column; gap: 0.75rem; min-width: 0; font-size: 0.85rem; overflow-wrap: anywhere; }
    .jf-intro, .jf-muted { color: var(--text-muted); line-height: 1.5; }
    .jf-toolbar { display: flex; flex-wrap: wrap; gap: 0.5rem; align-items: center; }
    .jf-body { display: flex; flex-direction: column; gap: 0.6rem; }
    .jf-head { display: flex; gap: 0.9rem; align-items: center; flex-wrap: wrap; }
    .jf-score { padding: 0.35rem 0.7rem; border-radius: var(--radius); border: 2px solid var(--bad); background: var(--bad-dim); white-space: nowrap; }
    .jf-score strong { font-size: 1.6rem; }
    .jf-tone--ok { border-color: var(--ok); background: var(--ok-dim); }
    .jf-tone--warn { border-color: var(--warn); background: var(--warn-dim); }
    .jf-verdict { font-weight: 600; }
    .jf-h { margin: 0.4rem 0 0.25rem; font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--text-dim); }
    .jf-list { list-style: none; display: flex; flex-direction: column; gap: 0.35rem; }
    .jf-list li { display: flex; flex-direction: column; gap: 0.2rem; padding: 0.45rem 0.6rem; border-radius: var(--radius); border: 1px solid var(--border-subtle); background: var(--surface-2); line-height: 1.45; }
    .jf-fold > summary, .jf-criterion > summary { cursor: pointer; }
    .jf-criterion > :not(summary) { display: block; margin-top: 0.3rem; }
    .jf-quote { color: var(--text-muted); }
    .jf-notice { padding: 0.5rem 0.7rem; border-radius: var(--radius); border: 1px dashed var(--warn); background: var(--warn-dim); }
    .jf-errors { padding: 0.5rem 0.7rem; border-radius: var(--radius); border: 1px solid var(--bad); background: var(--bad-dim); }
  `;

  function mount(root, options) {
    const opts = options || {};
    const doFetch = opts.fetch || ((...args) => window.fetch(...args));
    const send = opts.send || ((prompt) => window.sendTerminalPrompt(prompt));
    const doc = root.ownerDocument;
    if (!doc.getElementById(STYLE_ID)) {
      const style = doc.createElement('style');
      style.id = STYLE_ID;
      style.textContent = CSS;
      doc.head.appendChild(style);
    }
    root.classList.add('jf');
    root.innerHTML = `<p class="jf-intro"></p>
      <div class="jf-toolbar"><button class="btn btn--sm btn--primary jf-run" type="button"></button>
        <span class="jf-message" role="status" aria-live="polite"></span></div>
      <div class="jf-body"></div>`;
    const intro = root.querySelector('.jf-intro');
    const button = root.querySelector('.jf-run');
    const message = root.querySelector('.jf-message');
    const body = root.querySelector('.jf-body');
    const state = { data: null, sig: null, pending: null, said: null };

    function say(key, vars) {
      state.said = key ? { key, vars } : null;
      message.textContent = key ? tr(key, vars) : '';
    }

    const round = () => Number((state.data && state.data.evaluacion && state.data.evaluacion.ronda) || 0);

    function paint() {
      intro.textContent = tr('intro');
      button.textContent = tr('run');
      button.disabled = state.pending !== null;
      const sig = JSON.stringify([state.data, state.pending]);
      if (sig === state.sig) return;
      state.sig = sig;
      body.innerHTML = state.data ? render(state.data, { pending: state.pending !== null }) : '';
    }

    async function refresh() {
      try {
        const res = await doFetch('/api/judge-final', { cache: 'no-store' });
        const data = await res.json();
        if (!res.ok || !data || data.ok === false) throw new Error((data && data.error) || `HTTP ${res.status}`);
        state.data = data;
      } catch (err) {
        state.data = { errores: [tr('queryFailed', { reason: err && err.message ? err.message : err })] };
      }
      if (state.pending !== null && round() > state.pending) {
        state.pending = null;
        say('arrived', { n: round() });
      }
      paint();
      return state.data;
    }

    async function run() {
      let prompt = null;
      try {
        const res = await doFetch('/api/judge-final/run', {
          method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}',
        });
        const result = await res.json();
        if (result && result.ok) prompt = result.prompt;
      } catch (_) { /* reported below */ }
      if (!prompt) {
        say('requestFailed');
        return false;
      }
      let delivered = false;
      try { delivered = await send(prompt); } catch (_) { delivered = false; }
      if (delivered === false) {
        say('notDelivered');
        return false;
      }
      state.pending = round();
      say('sent', { prompt });
      paint();
      return true;
    }

    function relabel() {
      if (!root.isConnected) {
        doc.removeEventListener('languagechange', relabel);
        return;
      }
      if (state.said) say(state.said.key, state.said.vars);
      state.sig = null;
      paint();
    }
    doc.addEventListener('languagechange', relabel);
    button.addEventListener('click', () => { run(); });
    paint();

    return { refresh, run, get data() { return state.data; } };
  }

  window.JudgeFinal = { mount, render };
})();
