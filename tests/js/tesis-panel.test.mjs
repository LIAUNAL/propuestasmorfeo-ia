/**
 * tesis-panel.js: the read-only «Tesis» tab. The tab only exists in the thesis
 * flow; the panel draws what GET /api/tesis returns and escapes every value.
 */

import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';

import { createViewerHarness, DASHBOARD_STATIC, flush } from './harness.mjs';

const SCRIPT = readFileSync(path.join(DASHBOARD_STATIC, 'tesis-panel.js'), 'utf8');

const json = (body, code = 200) => ({
  ok: code < 400, status: code, json: async () => body, text: async () => JSON.stringify(body),
});

const status = (flujo) => ({
  flujo, active_run: '2026-12-demo', all_runs: ['2026-12-demo'], totals: { total_words: 10 },
  sections: [], gates: [], telemetria: [], pipeline_units: [], artifacts: [],
});

function thesis(modalidad = 'final') {
  return {
    ok: true, run: '2026-12-demo', flujo: 'tesis', disponible: true, errores: [],
    estructura: {
      modalidad, pregunta: 'How can <b>views</b> be fused?', objetivo_general: '',
      subproblemas: [1, 2, 3].map(n => ({ id: `SP${n}`, titulo: `Problem ${n}`, familias: ['Attention'] })),
      objetivos: [1, 2, 3].map(n => ({ id: `OE${n}`, subproblema: `SP${n}`, texto: `Objective ${n}` })),
      hipotesis: [{ id: 'H1', texto: 'Gates help', objetivos: ['OE1'], veredicto: 'supported' }],
      aportes: [{ id: 'C1', texto: 'A gated model', objetivos: ['OE1', 'OE2'] }],
      actividades: [{ id: 'A1', objetivo: 'OE1', texto: 'Align the views', inicio: 1, fin: 4 }],
      papers: [{ id: 'p1', titulo: 'GateNet', objetivos: ['OE1', 'OE2'], capitulo: '70_chapter' }],
    },
    estado_arte: { palabras: 3200, meta_palabras: 6000, referencias: 41, minimo_referencias: 40, tablas: 2 },
    papers: [{ id: 'p1', titulo: 'GateNet', proyecto: 'gate', objetivos: ['OE1', 'OE2'], capitulo: '70_chapter',
      confirmado: true, importado: '2026-12-15', cambio: true, figuras_pendientes: 2 }],
    hallazgos: [
      { severity: 'warning', message: 'a warning', file: 'x.tex', line: 3 },
      { severity: 'error', message: 'OE3 has no <i>paper</i>', file: 'estructura.json', line: null },
    ],
  };
}

async function harness(t, { flujo = 'tesis', body = thesis() } = {}) {
  const viewer = await createViewerHarness({ numPages: 1 });
  t.after(() => viewer.dispose());
  viewer.window.eval(SCRIPT);
  viewer.window.fetch = async (url) => {
    const u = String(url);
    if (u.includes('/api/tesis')) return json(body, body.ok ? 200 : 404);
    if (u.includes('/api/status')) return json(status(flujo));
    return json({}, 503);
  };
  await viewer.viewer('loadStatusNow');
  await flush();
  return viewer;
}

async function opened(t, opts) {
  const viewer = await harness(t, opts);
  await viewer.viewer('navigateTab', 'tesis');
  await flush();
  return viewer;
}

const button = (doc, tab) => Array.from(doc.querySelectorAll('.tab-nav__btn'))
  .find(b => (b.getAttribute('onclick') || '').includes(`'${tab}'`));

test('the tab exists only in the thesis flow and hides the proposal tabs there', async (t) => {
  const thesisDoc = (await harness(t)).window.document;
  assert.equal(button(thesisDoc, 'tesis').textContent, 'Tesis');
  for (const tab of ['trees', 'novedad', 'convocatorias']) assert.equal(button(thesisDoc, tab).hidden, true, tab);
  assert.equal(thesisDoc.getElementById('flujoBadge').textContent, 'Flujo tesis');
  for (const flujo of ['base', 'sgr']) {
    const doc = (await harness(t, { flujo })).window.document;
    assert.equal(button(doc, 'tesis'), undefined, flujo);
    for (const tab of ['trees', 'novedad', 'convocatorias']) assert.equal(button(doc, tab).hidden, false, `${flujo} ${tab}`);
  }
});

test('the final modality shows counters, chapters, papers and findings, escaped', async (t) => {
  const viewer = await opened(t);
  const pane = viewer.window.document.getElementById('pane-tesis');
  assert.match(pane.textContent, /3200 \/ 6000/);
  assert.match(pane.textContent, /41 \/ 40/);
  assert.equal(pane.querySelectorAll('.ts-meter.is-ok').length, 1);
  assert.match(pane.querySelector('[data-objective="OE2"]').textContent, /GateNet/);
  const paper = pane.querySelector('[data-paper="p1"]').textContent;
  assert.match(paper, /El paper cambió después de importarlo/);
  assert.match(pane.querySelector('.ts-finding').textContent, /OE3 has no <i>paper<\/i>/, 'errors go first');
  assert.equal(pane.querySelectorAll('p b b, .ts-finding i').length, 0);
  assert.equal(pane.querySelector('button, input, textarea'), null, 'the panel is read only');
});

test('the proposal modality shows activities and no papers', async (t) => {
  const viewer = await opened(t, { body: { ...thesis('propuesta'), papers: [] } });
  const pane = viewer.window.document.getElementById('pane-tesis');
  assert.match(pane.querySelector('[data-objective="OE1"]').textContent, /Align the views meses 1 a 4/);
  assert.equal(pane.querySelector('[data-paper]'), null);
  assert.doesNotMatch(pane.textContent, /Papers conectados/);
});

const planned = (id, estado, extra = {}) => ({
  id, estado, titulo: `Paper <i>${id}</i>`, idea: 'Views fail. A gate may help.', objetivos: ['OE1'], hipotesis: ['H1'],
  datos: 'Field_set', tipo: 'experimental', carpeta: '', aprobado: estado !== 'propuesto', paper: null, comando: '', ...extra,
});

test('the paper plan shows the state and the next step of each paper in both modalities', async (t) => {
  const command = `smith init /home/me/gate --kind experimental --title 'What'"'"'s next' --topic 'Views & "gates"'`;
  const plan = [planned('pp1', 'propuesto'), planned('pp2', 'aprobado', { carpeta: '/home/me/gate', comando: command }),
    planned('pp3', 'en curso', { carpeta: '/home/me/two' }), planned('pp4', 'manuscrito', { carpeta: '/home/me/three' }),
    planned('pp5', 'vinculado', { paper: 'p1' }), planned('pp6', 'importado', { paper: 'p2' })];
  for (const modalidad of ['propuesta', 'final']) {
    const viewer = await opened(t, { body: { ...thesis(modalidad), plan_papers: plan } });
    const pane = viewer.window.document.getElementById('pane-tesis');
    const row = (id) => pane.querySelector(`[data-plan="${id}"]`);
    assert.match(row('pp1').textContent, /Propuesto[\s\S]*Falta tu aprobación/);
    assert.match(row('pp2').textContent, /Aprobado/);
    assert.equal(row('pp2').querySelector('code').textContent, command);
    assert.match(row('pp3').textContent, /En curso en papersmith[\s\S]*\/home\/me\/two/);
    assert.match(row('pp4').textContent, /Manuscrito listo/);
    assert.match(row('pp5').textContent, /Vinculado[\s\S]*p1/);
    assert.match(row('pp6').textContent, /Importado[\s\S]*p2/);
    assert.equal(pane.querySelectorAll('[data-plan] i').length, 0, 'escaped');
    const buttons = pane.querySelectorAll('button');
    assert.equal(buttons.length, 1, 'only the command can be copied; nothing writes');
    const copied = [];
    viewer.window.copyCommand = (text) => copied.push(text);
    buttons[0].click();
    assert.deepEqual(copied, [command]);
  }
});

test('without a plan the panel says when it is proposed, and an early linked paper shows in the proposal', async (t) => {
  const body = { ...thesis('propuesta'), plan_papers: [] };
  body.papers = [{ ...body.papers[0], objetivos: [], capitulo: '', importado: null, cambio: null }];
  const pane = (await opened(t, { body })).window.document.getElementById('pane-tesis');
  assert.match(pane.textContent, /Al cerrar la fase T3/);
  assert.match(pane.querySelector('[data-paper="p1"]').textContent, /sin asignar/);
});

test('a failed read shows its error, and the language change redraws the panel', async (t) => {
  const failed = await opened(t, { body: { ok: false, error: 'No hay una corrida activa seleccionada' } });
  assert.match(failed.window.document.getElementById('pane-tesis').textContent, /No hay una corrida activa/);
  const viewer = await opened(t);
  viewer.window.i18n.setLanguage('en');
  await flush();
  assert.match(viewer.window.document.getElementById('pane-tesis').textContent, /State of the art/);
  assert.equal(button(viewer.window.document, 'tesis').textContent, 'Thesis');
});

test('thesis units are numbered T1, T6 final', async (t) => {
  const viewer = await harness(t);
  assert.equal(await viewer.viewer('formatPhaseNumber', 'fase_t1'), 'Fase T1');
  assert.equal(await viewer.viewer('formatPhaseNumber', 'fase_t6_final'), 'Fase T6 final');
});
