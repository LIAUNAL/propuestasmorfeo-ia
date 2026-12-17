/**
 * reconstruccion-panel.js: the «Reconstrucción» tab, read only.
 *
 * It reads GET /api/reconstruccion (what scripts/reconstruccion.py,
 * plan_mejora.py, evaluaciones.py and carta_respuesta.py wrote) and draws, in
 * one root:
 *   head   the draft and its type (suggested, confidence, agreed), and the
 *          errors of the read
 *   judge  the stage judge (judge-avance.js) with etapa 'borrador': the score
 *   body   the reconstructed tree with the draft's quotes and the unclear
 *          areas, the state of each section, the improvement plan, the
 *          observations of each juror with the plan item that answers them,
 *          and the response letter; or the empty state with the command
 * The work happens in the terminal with /propuesta-reconstruir: the panel never
 * writes. Every value is escaped; what the draft and the jurors say is shown as
 * written.
 *
 * Public surface (window.ReconstruccionPanel):
 *   mount(root, { interval, fetch }) -> { refresh(), start(), stop(), data, judge }
 *   render(data) -> { head, body } HTML (pure)
 */
(function () {
  'use strict';

  const tr = (key, vars) => (window.i18n ? window.i18n.t(`panel.reconstruccionPanel.${key}`, vars) : key);
  const esc = (v) => String(v == null ? '' : v).replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  })[c]);
  const list = (v) => (Array.isArray(v) ? v.filter((x) => x && typeof x === 'object') : []);
  const cap = (s) => (s ? s[0].toUpperCase() + s.slice(1) : s);
  const label = (prefix, id) => (id ? tr(`${prefix}${cap(String(id))}`) : '');

  const AREAS = ['problema_central', 'causas', 'efectos', 'objetivo_general', 'objetivos_especificos', 'hipotesis'];
  const AREA_KEYS = {
    problema_central: 'areaProblem', causas: 'areaCauses', efectos: 'areaEffects',
    objetivo_general: 'areaGeneral', objetivos_especificos: 'areaSpecific', hipotesis: 'areaHypotheses',
  };
  const TONE = { presente: 'badge--ok', aplicado: 'badge--ok', parcial: 'badge--warn', abierto: 'badge--warn',
    aplazado: 'badge--warn', ausente: 'badge--bad', descartado: 'badge--bad' };

  const STYLE_ID = 'reconstruccion-panel-styles';
  const CSS = `
    .rc-muted { color: var(--text-muted); font-size: 0.82rem; }
    .rc-quote { margin: 0.25rem 0 0; padding-left: 0.6rem; border-left: 3px solid var(--border); font-style: italic;
      color: var(--text-muted); font-size: 0.82rem; overflow-wrap: anywhere; }
    .rc-area { margin: 0 0 0.75rem; }
    .rc-area ul { margin: 0.25rem 0 0; padding-left: 1rem; }
    .rc-area li { margin-bottom: 0.4rem; }
    .rc-stale, .rc-errors { background: var(--surface-2); border-left: 3px solid var(--warn, #c90); padding: 0.5rem 0.75rem;
      margin: 0 0 0.75rem; font-size: 0.85rem; }
    .rc-scroll { overflow-x: auto; }
    .rc-table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
    .rc-table th, .rc-table td { text-align: left; vertical-align: top; padding: 0.5rem; border-bottom: 1px solid var(--border); }
    .rc-juror { margin: 0 0 1rem; }
    .rc-juror ol { margin: 0.25rem 0 0; padding-left: 1.2rem; }
    .rc-juror li { margin-bottom: 0.6rem; }
    .rc-counts { display: flex; flex-wrap: wrap; gap: 0.4rem; margin: 0 0 0.6rem; }`;

  function panel(key, body, meta, rc) {
    return `<section class="panel"${rc ? ` data-rc="${rc}"` : ''}><div class="panel__header"><div class="panel__title">${tr(key)}</div>${
      meta ? `<span class="panel__meta">${meta}</span>` : ''}</div>${body}</section>`;
  }

  const badge = (state, text) => `<span class="badge ${TONE[state] || ''}">${esc(text)}</span>`;
  const quote = (text) => (text ? `<blockquote class="rc-quote">${esc(text)}</blockquote>` : '');

  function typePanel(data) {
    const kind = data.tipo || {};
    const draft = data.borrador || {};
    const agreed = kind.acordado && kind.acordado.tipo;
    const rows = [
      `<p><b>${tr('suggested')}</b> ${kind.sugerido ? esc(label('type', kind.sugerido)) : `<span class="rc-muted">${tr('none')}</span>`}${
        Number.isFinite(Number(kind.confianza)) && kind.sugerido ? ` <span class="rc-muted">${tr('confidence', { n: Math.round(Number(kind.confianza) * 100) })}</span>` : ''}</p>`,
      `<p><b>${tr('agreed')}</b> ${agreed ? badge('presente', label('type', agreed)) : badge('abierto', tr('notAgreed'))}${
        kind.coincide === false ? ` <span class="rc-muted">${tr('otherFlow', { flow: esc(kind.flujo_proyecto) })}</span>` : ''}</p>`,
      draft.archivo ? `<p class="rc-muted">${tr('draft', { file: esc(draft.archivo), words: esc(draft.palabras) })}</p>` : '',
    ];
    return panel('typeTitle', rows.join(''), null, 'tipo');
  }

  function errorsBlock(errors) {
    return errors.length ? `<div class="rc-errors">${errors.map((e) => `<div>${esc(e)}</div>`).join('')}</div>` : '';
  }

  function treePanel(data) {
    const tree = data.arbol || {};
    const unclear = new Map(list(tree.no_claro).map((e) => [e.area, e.razon]));
    const areas = AREAS.map((area) => {
      const value = tree[area];
      const values = Array.isArray(value) ? list(value) : (value && typeof value === 'object' ? [value] : []);
      const body = values.length
        ? `<ul>${values.map((v) => `<li>${esc(v.texto)}${quote(v.cita)}</li>`).join('')}</ul>`
        : `<div class="rc-muted">${unclear.has(area) ? `${badge('parcial', tr('unclear'))} ${esc(unclear.get(area))}` : tr('none')}</div>`;
      return `<div class="rc-area" data-area="${area}"><b>${tr(AREA_KEYS[area])}</b>${body}</div>`;
    }).join('');
    const sections = list(tree.secciones).map((s) => `<tr data-section="${esc(s.seccion)}" data-state="${esc(s.estado)}">
      <td>${esc(s.seccion)}${unclear.has(s.seccion) ? `<div class="rc-muted">${esc(unclear.get(s.seccion))}</div>` : ''}</td>
      <td>${badge(s.estado, label('section', s.estado))}</td></tr>`).join('');
    const stale = data.vigente === false ? `<p class="rc-stale">${tr('stale')}</p>` : '';
    return panel('treeTitle', `${stale}${areas}${sections ? `<div class="rc-scroll"><table class="rc-table"><thead><tr>
      <th>${tr('section')}</th><th>${tr('state')}</th></tr></thead><tbody>${sections}</tbody></table></div>` : ''}`,
    tree.fecha ? esc(tree.fecha) : null, 'arbol');
  }

  function planPanel(plan) {
    if (!plan) return panel('planTitle', `<p class="rc-muted">${tr('noPlan')}</p>`, null, 'plan');
    const counts = Object.entries(plan.conteo || {}).map(([state, n]) => badge(state, `${label('item', state)}: ${Number(n) || 0}`)).join('');
    const rows = list(plan.items).map((i) => `<tr data-item="${esc(i.id)}" data-state="${esc(i.estado)}">
      <td><b>${esc(i.id)}</b></td><td>${esc(i.texto)}<div class="rc-muted">${esc(i.fuente)}${i.unidad ? ` · ${esc(i.unidad)}` : ''}</div></td>
      <td>${esc(label('priority', i.prioridad))}</td><td>${badge(i.estado, label('item', i.estado))}</td>
      <td>${i.respuesta ? esc(i.respuesta) : `<span class="rc-muted">${tr('none')}</span>`}</td></tr>`).join('');
    const meta = `${tr('round', { n: esc(plan.ronda) })} · ${esc(label('plan', plan.estado))}`;
    return panel('planTitle', `<div class="rc-counts">${counts}</div><div class="rc-scroll"><table class="rc-table"><thead><tr>
      <th>${tr('item')}</th><th>${tr('action')}</th><th>${tr('priority')}</th><th>${tr('state')}</th><th>${tr('answer')}</th>
      </tr></thead><tbody>${rows}</tbody></table></div>`, meta, 'plan');
  }

  function point(o) {
    const item = o.item;
    const answer = item
      ? `<div>${badge(item.estado, `${item.id} · ${label('item', item.estado)}`)} ${esc(item.respuesta)}</div>`
      : `<div class="rc-muted">${tr('noItem')}</div>`;
    return `<li data-point="${esc(o.id)}"><span class="badge">${esc(label('kind', o.tipo))}</span> ${esc(o.resumen)}${quote(o.cita)}${answer}</li>`;
  }

  function jurorsPanel(evals) {
    const body = list(evals.jurados).map((j) => `<div class="rc-juror" data-juror="${esc(j.id)}">
      <b>${esc(j.tratamiento || j.id)}</b> <span class="badge">${esc(label('tone', j.tono))}</span>
      <div class="rc-muted">${esc(j.sintesis)}</div><ol>${list(j.observaciones).map(point).join('')}</ol></div>`).join('');
    return panel('jurorsTitle', body || `<p class="rc-muted">${tr('none')}</p>`, tr('round', { n: esc(evals.ronda) }), 'jurados');
  }

  function letterPanel(letter) {
    if (!letter) return panel('letterTitle', `<p class="rc-muted">${tr('noLetter')}</p>`, null, 'carta');
    const texts = letter.textos || {};
    const file = (key, path, fallback) => `<p><b>${tr(key)}</b> ${path ? `<code>${esc(path)}</code>` : `<span class="rc-muted">${tr(fallback)}</span>`}</p>`;
    return panel('letterTitle', `${file('letterTex', letter.tex, 'none')}${file('letterPdf', letter.pdf, 'notCompiled')}${
      file('marked', letter.manuscrito_cambios, 'none')}${texts.agradecimiento ? `<p>${esc(texts.agradecimiento)}</p>` : ''}${
      texts.aclaracion_general ? `<p><b>${tr('general')}</b> ${esc(texts.aclaracion_general)}</p>` : ''}`,
    tr('round', { n: esc(letter.ronda) }), 'carta');
  }

  function render(data) {
    const d = data || {};
    const errors = Array.isArray(d.errores) ? d.errores : [];
    if (!d.disponible) {
      return { head: '', body: panel('title', `<div class="tree-empty"><p>${tr('empty', { command: esc(d.comando || '/propuesta-reconstruir') })}</p>${
        errors.map((e) => `<small>${esc(e)}</small>`).join('')}</div>`) };
    }
    return {
      head: errorsBlock(errors) + typePanel(d),
      body: treePanel(d) + planPanel(d.plan) + (d.evaluaciones ? jurorsPanel(d.evaluaciones) + letterPanel(d.carta) : ''),
    };
  }

  function mount(root, options) {
    const opts = options || {};
    const doFetch = opts.fetch || ((...args) => window.fetch(...args));
    const interval = Number(opts.interval) > 0 ? Number(opts.interval) : 5000;
    let timer = null;
    let signature = null;

    if (!document.getElementById(STYLE_ID)) {
      const style = document.createElement('style');
      style.id = STYLE_ID;
      style.textContent = CSS;
      document.head.appendChild(style);
    }
    root.innerHTML = `<div data-rc-slot="head"></div>
      <section class="panel"><div class="panel__header"><div class="panel__title" data-rc-title="score">${tr('scoreTitle')}</div></div>
      <div data-rc-slot="judge"></div></section><div data-rc-slot="body"></div>`;
    const slots = { head: root.querySelector('[data-rc-slot="head"]'), body: root.querySelector('[data-rc-slot="body"]') };
    const judge = window.JudgeAvance
      ? window.JudgeAvance.mount(root.querySelector('[data-rc-slot="judge"]'), { etapa: 'borrador', interval, fetch: doFetch })
      : null;
    const controller = { data: null, judge, refresh, start, stop };

    function draw() {
      const html = render(controller.data);
      slots.head.innerHTML = html.head;
      slots.body.innerHTML = html.body;
    }

    async function refresh() {
      let data;
      try {
        const res = await doFetch('/api/reconstruccion', { cache: 'no-store' });
        data = await res.json();
        if (!res.ok || !data.ok) throw new Error(data.error || `HTTP ${res.status}`);
      } catch (err) {
        data = { disponible: false, errores: [err.message || String(err)] };
      }
      controller.data = data;
      const next = JSON.stringify(data);
      if (next === signature) return;
      signature = next;
      draw();
    }

    function start() {
      refresh();
      if (judge) judge.start();
      if (!timer) timer = setInterval(() => { if (!document.hidden) refresh(); }, interval);
    }

    function stop() {
      if (timer) clearInterval(timer);
      timer = null;
      if (judge) judge.stop();
    }

    document.addEventListener('languagechange', () => {
      const title = root.querySelector('[data-rc-title="score"]');
      if (title) title.textContent = tr('scoreTitle');
      if (controller.data) draw();
    });
    return controller;
  }

  window.ReconstruccionPanel = { mount, render };
})();
