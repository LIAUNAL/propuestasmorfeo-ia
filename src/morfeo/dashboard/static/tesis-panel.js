/**
 * tesis-panel.js: the «Tesis» tab of the thesis flow, read only.
 *
 * It reads GET /api/tesis (artefactos/tesis/estructura.json and what
 * scripts/tesis.py derives from it) and draws, in one root:
 *   - the modality, the research question and the general objective;
 *   - the state of the art against its targets (words, references, tables);
 *   - one row per specific objective: subproblem, hypotheses, contributions and
 *     either its planned activities (proposal) or its chapters (final);
 *   - the plan of papers to write with papersmith, with the state of each one
 *     and the `smith init` command to copy;
 *   - the linked papersmith papers (always in the final modality, and in a
 *     proposal once there is one);
 *   - the findings of the check.
 * Approving and linking a paper happen in the terminal: the panel never writes.
 * Every value is escaped; what the student wrote is shown as written.
 *
 * Public surface (window.TesisPanel):
 *   mount(root, { interval, fetch }) -> { refresh(), start(), stop(), data }
 *   render(data) -> HTML (pure)
 *   structure(stem, guide, options) -> { code, title, body, connections } of one
 *     section, from GET /api/guide/tesis; `null` when the guide has no block
 *   markdown(text) -> HTML of a guide block, escaped (pure)
 */
(function () {
  'use strict';

  const tr = (key, vars) => (window.i18n ? window.i18n.t(`panel.tesisPanel.${key}`, vars) : key);
  const esc = (v) => String(v == null ? '' : v).replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  })[c]);
  const list = (v) => (Array.isArray(v) ? v.filter((x) => x && typeof x === 'object') : []);
  const ids = (v) => (Array.isArray(v) ? v.filter((x) => typeof x === 'string') : []);
  const linked = (items, oid) => list(items).filter((x) => ids(x.objetivos).includes(oid));

  const STYLE_ID = 'tesis-panel-styles';
  const CSS = `
    .ts-meters { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 0.75rem; }
    .ts-meter { background: var(--surface-2); border-radius: var(--radius); padding: 0.75rem; }
    .ts-meter b { font-size: 1.25rem; }
    .ts-meter progress { width: 100%; height: 6px; accent-color: var(--accent); }
    .ts-meter.is-ok progress { accent-color: var(--ok); }
    .ts-scroll { overflow-x: auto; }
    .ts-table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
    .ts-table th, .ts-table td { text-align: left; vertical-align: top; padding: 0.5rem; border-bottom: 1px solid var(--border); }
    .ts-table ul { margin: 0; padding-left: 1rem; }
    .ts-table .badge { white-space: nowrap; overflow-wrap: normal; word-break: normal; }
    .ts-plan td:first-child { width: 34%; }
    .ts-step { overflow-wrap: anywhere; }
    .ts-step code { display: block; margin: 0.25rem 0; font-size: 0.78rem; overflow-wrap: anywhere; }
    .ts-muted { color: var(--text-muted); font-size: 0.82rem; }
    .ts-finding { padding: 0.4rem 0; border-bottom: 1px solid var(--border-subtle); font-size: 0.85rem; overflow-wrap: anywhere; }
    @media (max-width: 720px) {
      .ts-plan thead { display: none; }
      .ts-plan, .ts-plan tbody, .ts-plan tr, .ts-plan td { display: block; width: auto !important; }
      .ts-plan tr { padding: 0.5rem 0; border-bottom: 1px solid var(--border); }
      .ts-plan td { padding: 0.25rem 0; border-bottom: 0; }
      .ts-plan td[data-label]::before { content: attr(data-label) ': '; color: var(--text-muted); }
    }`;

  function items(values) {
    const filled = values.filter(Boolean);
    return filled.length ? `<ul>${filled.map((v) => `<li>${v}</li>`).join('')}</ul>` : `<span class="ts-muted">${tr('none')}</span>`;
  }

  function panel(title, body, meta) {
    return `<section class="panel"><div class="panel__header"><div class="panel__title">${title}</div>${
      meta ? `<span class="panel__meta">${meta}</span>` : ''}</div>${body}</section>`;
  }

  function meter(label, value, target) {
    const n = Number(value) || 0;
    return `<div class="ts-meter${n >= target ? ' is-ok' : ''}"><span class="ts-muted">${label}</span><br><b>${n}</b> / ${target}
      <progress max="${target}" value="${Math.min(n, target)}" aria-label="${label}"></progress></div>`;
  }

  function objectives(e) {
    const final = e.modalidad === 'final';
    const problems = list(e.subproblemas);
    const rows = list(e.objetivos).map((o) => {
      const p = problems.find((x) => x.id === o.subproblema) || {};
      const last = final
        ? linked(e.papers, o.id).map((x) => `${esc(x.titulo || x.id)} <span class="ts-muted">${esc(x.capitulo)}</span>`)
        : list(e.actividades).filter((a) => a.objetivo === o.id)
          .map((a) => `${esc(a.texto)} <span class="ts-muted">${tr('months', { from: esc(a.inicio), to: esc(a.fin) })}</span>`);
      return `<tr data-objective="${esc(o.id)}"><td><b>${esc(o.id)}</b> ${esc(o.texto) || `<span class="ts-muted">${tr('pending')}</span>`}</td>
        <td>${esc(p.titulo) || `<span class="ts-muted">${tr('pending')}</span>`}<div class="ts-muted">${ids(p.familias).map(esc).join(' · ')}</div></td>
        <td>${items(linked(e.hipotesis, o.id).map((h) => `<b>${esc(h.id)}</b> ${esc(h.texto)}${h.veredicto ? ` <span class="badge">${esc(h.veredicto)}</span>` : ''}`))}</td>
        <td>${items(linked(e.aportes, o.id).map((a) => esc(a.texto)))}</td>
        <td>${items(last)}</td></tr>`;
    }).join('');
    return `<div class="ts-scroll"><table class="ts-table"><thead><tr><th>${tr('objective')}</th><th>${tr('problem')}</th>
      <th>${tr('hypotheses')}</th><th>${tr('contributions')}</th><th>${final ? tr('chapters') : tr('activities')}</th></tr></thead>
      <tbody>${rows}</tbody></table></div>`;
  }

  function paperState(p) {
    if (p.importado && p.cambio) return ['badge--warn', tr('paperChanged')];
    if (p.importado) return ['badge--ok', tr('paperImported', { date: esc(p.importado) })];
    if (p.confirmado) return ['badge--warn', tr('paperConfirmed')];
    return ['badge--bad', tr('paperUnconfirmed')];
  }

  // State of a planned paper (scripts/tesis_papers.py plan_state) -> tone and text key.
  const PLAN_STATES = {
    propuesto: ['badge--warn', 'Proposed'],
    aprobado: ['badge--warn', 'Approved'],
    'en curso': ['badge--warn', 'InProgress'],
    manuscrito: ['badge--ok', 'Manuscript'],
    vinculado: ['badge--ok', 'Linked'],
    importado: ['badge--ok', 'Imported'],
  };

  function plan(values) {
    if (!values.length) return `<p class="ts-muted">${tr('noPlan')}</p>`;
    return `<div class="ts-scroll"><table class="ts-table ts-plan"><thead><tr><th>${tr('paper')}</th><th>${tr('objectives')}</th>
      <th>${tr('kind')}</th><th>${tr('state')}</th><th>${tr('nextStep')}</th></tr></thead><tbody>${values.map((p) => {
      const [tone, key] = PLAN_STATES[p.estado] || ['', ''];
      const command = p.comando ? `<code>${esc(p.comando)}</code>
        <button type="button" class="btn" data-copy="${esc(p.comando)}">${tr('copy')}</button>` : '';
      return `<tr data-plan="${esc(p.id)}"><td><b>${esc(p.id)}</b> ${esc(p.titulo)}<div class="ts-muted">${esc(p.idea)}</div>${
        p.datos ? `<div class="ts-muted">${tr('data', { data: esc(p.datos) })}</div>` : ''}</td>
        <td data-label="${tr('objectives')}">${ids(p.objetivos).map(esc).join(', ')}<div class="ts-muted">${ids(p.hipotesis).map(esc).join(', ')}</div></td>
        <td data-label="${tr('kind')}">${esc(p.tipo)}</td>
        <td data-label="${tr('state')}"><span class="badge ${tone}">${key ? tr(`plan${key}`) : esc(p.estado)}</span></td>
        <td class="ts-step">${key ? tr(`step${key}`, { paper: esc(p.paper) }) : ''}${command}${
        p.carpeta && !p.comando ? `<div class="ts-muted">${esc(p.carpeta)}</div>` : ''}</td></tr>`;
    }).join('')}</tbody></table></div>`;
  }

  function papers(values) {
    if (!values.length) return `<p class="ts-muted">${tr('noPapers')}</p>`;
    return `<div class="ts-scroll"><table class="ts-table"><thead><tr><th>${tr('paper')}</th><th>${tr('objectives')}</th>
      <th>${tr('project')}</th><th>${tr('state')}</th><th>${tr('figures')}</th></tr></thead><tbody>${values.map((p) => {
      const [tone, label] = paperState(p);
      return `<tr data-paper="${esc(p.id)}"><td><b>${esc(p.id)}</b> ${esc(p.titulo)}<div class="ts-muted">${esc(p.capitulo)}</div></td>
        <td>${ids(p.objetivos).map(esc).join(', ') || `<span class="ts-muted">${tr('unassigned')}</span>`}</td><td>${esc(p.proyecto)}</td>
        <td><span class="badge ${tone}">${label}</span></td><td>${Number(p.figuras_pendientes) || 0}</td></tr>`;
    }).join('')}</tbody></table></div>`;
  }

  function findings(values) {
    if (!values.length) return `<p class="ts-muted">${tr('noFindings')}</p>`;
    const order = (f) => (f.severity === 'error' ? 0 : 1);
    return values.slice().sort((a, b) => order(a) - order(b)).map((f) => `<div class="ts-finding">
      <span class="badge ${f.severity === 'error' ? 'badge--bad' : 'badge--warn'}">${f.severity === 'error' ? tr('error') : tr('warning')}</span>
      ${esc(f.message)} <span class="ts-muted">${esc(f.file)}${f.line ? `:${esc(f.line)}` : ''}</span></div>`).join('');
  }

  function render(data) {
    const errors = Array.isArray(data && data.errores) ? data.errores : [];
    if (!data || !data.disponible) {
      return panel(tr('title'), `<div class="tree-empty"><p>${tr('unavailable')}</p>${
        errors.map((e) => `<small>${esc(e)}</small>`).join('')}</div>`);
    }
    const e = data.estructura || {};
    const soa = data.estado_arte || {};
    const found = list(data.hallazgos);
    const count = (s) => found.filter((f) => f.severity === s).length;
    const text = (v) => esc(v) || `<span class="ts-muted">${tr('pending')}</span>`;
    return panel(tr('title'), `<p><b>${tr('question')}</b> ${text(e.pregunta)}</p><p><b>${tr('general')}</b> ${text(e.objetivo_general)}</p>`,
      e.modalidad === 'final' ? tr('final') : tr('proposal'))
      + panel(tr('soa'), `<div class="ts-meters">${meter(tr('words'), soa.palabras, Number(soa.meta_palabras) || 6000)}${
        meter(tr('references'), soa.referencias, Number(soa.minimo_referencias) || 40)}${
        meter(tr('tables'), soa.tablas, list(e.subproblemas).length || 3)}</div>`)
      + panel(tr('traceability'), objectives(e))
      + panel(tr('plan'), plan(list(data.plan_papers)))
      + (e.modalidad === 'final' || list(data.papers).length ? panel(tr('papers'), papers(list(data.papers))) : '')
      + panel(tr('findings'), findings(found), tr('counts', { errors: count('error'), warnings: count('warning') }));
  }

  // How the sections feed each other (guiaTesis_Agente.md and the checks of
  // scripts/tesis.py): [from, to, text key, modality when it only holds in one].
  const LINKS = [
    ['52_problem_statement', '53_state_of_the_art', 'problemSoa'],
    ['52_problem_statement', '55_objectives', 'problemObjectives'],
    ['52_problem_statement', '51_motivation', 'problemMotivation'],
    ['52_problem_statement', '64_conclusions', 'questionConclusions', 'final'],
    ['53_state_of_the_art', '51_motivation', 'soaMotivation'],
    ['53_state_of_the_art', '54_hypotheses', 'soaHypotheses'],
    ['54_hypotheses', '56_contributions', 'hypothesesContributions'],
    ['54_hypotheses', '64_conclusions', 'hypothesesConclusions', 'final'],
    ['55_objectives', '56_contributions', 'objectivesContributions'],
    ['55_objectives', '60_methodology', 'objectivesMethodology', 'propuesta'],
    ['55_objectives', '61_expected_results', 'objectivesResults', 'propuesta'],
    ['55_objectives', '70_chapter', 'objectivesChapters', 'final'],
    ['57_data', '60_methodology', 'dataMethodology', 'propuesta'],
    ['57_data', '70_chapter', 'dataChapters', 'final'],
    ['58_foundations', '60_methodology', 'foundationsMethodology', 'propuesta'],
    ['58_foundations', '70_chapter', 'foundationsChapters', 'final'],
    ['58_foundations', '65_symbols', 'foundationsSymbols'],
    ['59_computing', '70_chapter', 'computingChapters', 'final'],
    ['60_methodology', '62_schedule', 'methodologySchedule', 'propuesta'],
    ['61_expected_results', '50_abstract', 'resultsAbstract', 'propuesta'],
    ['70_chapter', '53_state_of_the_art', 'chaptersSoa', 'final'],
    ['70_chapter', '63_academic_products', 'chaptersProducts', 'final'],
    ['70_chapter', '64_conclusions', 'chaptersConclusions', 'final'],
    ['64_conclusions', '50_abstract', 'conclusionsAbstract', 'final'],
    ['50_abstract', '48_resumen', 'abstractResumen'],
  ];

  function structure(stem, guide, options) {
    const opts = options || {};
    const sections = (guide && guide.sections) || {};
    const titles = opts.titles || {};
    // Every paper chapter (70_ to 79_) follows the same block.
    const key = /^7\d_chapter$/.test(stem) ? '70_chapter' : stem;
    const block = sections[key];
    if (!block) return null;
    const node = (id, rel) => {
      const target = sections[id] || {};
      return { id, code: target.code || '§', title: target.title || titles[id] || id, rel: tr(`link.${rel}`) };
    };
    const live = LINKS.filter(([, , , modality]) => !modality || modality === (opts.modalidad || 'propuesta'));
    return {
      code: block.code, title: block.title || titles[stem] || stem, body: block.body,
      connections: {
        inputs: live.filter((l) => l[1] === key).map((l) => node(l[0], l[2])),
        outputs: live.filter((l) => l[0] === key).map((l) => node(l[1], l[2])),
      },
    };
  }

  // The Markdown the guide uses: paragraphs, "- " and "1. " lists whose items
  // continue on the next lines, **bold** and `code`.
  function markdown(text) {
    const inline = (v) => esc(v).replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>').replace(/`([^`]+)`/g, '<code>$1</code>');
    const blocks = [];
    let open = null;
    String(text || '').split('\n').forEach((line) => {
      const item = /^(-|\d+\.) +(.*)$/.exec(line);
      if (item) {
        const tag = item[1] === '-' ? 'ul' : 'ol';
        const last = blocks[blocks.length - 1];
        if (last && last.tag === tag) last.items.push(item[2]);
        else blocks.push({ tag, items: [item[2]] });
        open = blocks[blocks.length - 1];
      } else if (!line.trim()) {
        open = null;
      } else if (open) {
        open.items[open.items.length - 1] += ` ${line.trim()}`;
      } else {
        open = { tag: 'p', items: [line.trim()] };
        blocks.push(open);
      }
    });
    return blocks.map((b) => (b.tag === 'p' ? `<p>${inline(b.items[0])}</p>`
      : `<${b.tag}>${b.items.map((v) => `<li>${inline(v)}</li>`).join('')}</${b.tag}>`)).join('');
  }

  function mount(root, options) {
    const opts = options || {};
    const doFetch = opts.fetch || ((...args) => window.fetch(...args));
    let timer = null;
    let signature = null;
    const controller = { data: null, refresh, start, stop };

    if (!document.getElementById(STYLE_ID)) {
      const style = document.createElement('style');
      style.id = STYLE_ID;
      style.textContent = CSS;
      document.head.appendChild(style);
    }

    function draw() {
      root.innerHTML = render(controller.data);
    }

    async function refresh() {
      let data;
      try {
        const res = await doFetch('/api/tesis', { cache: 'no-store' });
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
      if (!timer) timer = setInterval(() => { if (!document.hidden) refresh(); }, opts.interval || 5000);
    }

    function stop() {
      if (timer) clearInterval(timer);
      timer = null;
    }

    root.addEventListener('click', (event) => {
      const button = event.target.closest('[data-copy]');
      if (!button) return;
      if (typeof window.copyCommand === 'function') window.copyCommand(button.dataset.copy, button);
      else if (navigator.clipboard) navigator.clipboard.writeText(button.dataset.copy);
    });
    document.addEventListener('languagechange', () => { if (controller.data) draw(); });
    return controller;
  }

  window.TesisPanel = { mount, render, structure, markdown };
})();
