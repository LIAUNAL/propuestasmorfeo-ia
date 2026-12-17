/**
 * reconstruccion-panel.js: the read-only «Reconstrucción» tab
 * (odd/tasks/reconstruccion-borrador.md, T6: S7). It draws what
 * GET /api/reconstruccion returns (type, reconstructed tree, improvement plan,
 * observations per juror and the response letter), mounts the stage judge with
 * etapa 'borrador' for the score, and escapes every value.
 */

import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';

import { createViewerHarness, DASHBOARD_STATIC, flush } from './harness.mjs';

const SCRIPT = readFileSync(path.join(DASHBOARD_STATIC, 'reconstruccion-panel.js'), 'utf8');
const JUDGE = readFileSync(path.join(DASHBOARD_STATIC, 'judge-avance.js'), 'utf8');

const json = (body, code = 200) => ({
  ok: code < 400, status: code, json: async () => body, text: async () => JSON.stringify(body),
});

const status = () => ({
  flujo: 'sgr', active_run: '2026-12-demo', all_runs: ['2026-12-demo'], totals: { total_words: 10 },
  sections: [], gates: [], telemetria: [], pipeline_units: [], artifacts: [],
});

const el = (texto) => ({ texto, cita: `cita de ${texto}` });

function full() {
  return {
    ok: true, run: '2026-12-demo', disponible: true, errores: [], comando: '/propuesta-reconstruir',
    borrador: { archivo: 'insumos/draft/borrador.pdf', formato: 'pdf', palabras: 4200, sha256: 'a' },
    tipo: { sugerido: 'sgr', confianza: 0.8, flujo_proyecto: 'sgr', coincide: true, acordado: { tipo: 'sgr', fecha: '2026-12-16' } },
    vigente: false,
    arbol: {
      tipo: 'sgr', problema_central: el('La red no anticipa las <b>avenidas</b>.'),
      causas: [el('Sensores escasos.')], efectos: [el('Pérdidas ribereñas.')], objetivo_general: null,
      objetivos_especificos: [el('Instalar sensores.')], hipotesis: [],
      secciones: [{ seccion: '13_presupuesto', estado: 'parcial', cita: 'x' }, { seccion: '14_cronograma_actividades', estado: 'ausente' }],
      no_claro: [{ area: 'objetivo_general', razon: 'No enuncia un objetivo general.' }],
    },
    plan: {
      ronda: 1, estado: 'aprobado', conteo: { abierto: 1, aplicado: 1, aplazado: 0, descartado: 0 },
      items: [
        { id: 'p1', fuente: 'jurado:evaluador-a-1', texto: 'Justificar los <i>sensores</i>.', prioridad: 'alta', estado: 'aplicado', respuesta: 'Se agregó.', unidad: 'fase6' },
        { id: 'p2', fuente: 'juez:borrador', texto: 'Precisar el cronograma.', prioridad: 'media', estado: 'abierto', respuesta: null, unidad: null },
      ],
    },
    evaluaciones: {
      ronda: 2, jurados: [{
        id: 'evaluador-a', tratamiento: 'Evaluador A', tono: 'constructivo', sintesis: 'Pide justificar el presupuesto.',
        observaciones: [
          { id: 'evaluador-a-1', tipo: 'fondo', cita: 'el presupuesto no justifica los sensores', resumen: 'Justificar.', item: { id: 'p1', estado: 'aplicado', respuesta: 'Se agregó.' } },
          { id: 'evaluador-a-2', tipo: 'pregunta', cita: '¿Quién mantiene la red?', resumen: 'Sostenibilidad.', item: null },
        ],
      }],
    },
    carta: {
      ronda: 2, tex: 'redaccion/respuesta/ronda-2/carta.tex', pdf: null, manuscrito_cambios: 'redaccion/main_cambios.tex',
      textos: { titulo: 'Alertas', agradecimiento: 'El equipo agradece la lectura.', aclaracion_general: 'La terminología se unificó.', jurados: {} },
    },
  };
}

async function opened(t, body = full()) {
  const viewer = await createViewerHarness({ numPages: 1 });
  t.after(() => viewer.dispose());
  viewer.window.eval(JUDGE);
  viewer.window.eval(SCRIPT);
  const calls = [];
  viewer.window.fetch = async (url) => {
    const u = String(url);
    calls.push(u);
    if (u.includes('/api/reconstruccion')) return json(body, body.ok ? 200 : 404);
    if (u.includes('/api/judge-avance')) return json({ ok: true, etapa: 'borrador', disponible: false, evaluacion: null, errores: [] });
    if (u.includes('/api/status')) return json(status());
    return json({}, 503);
  };
  await viewer.viewer('loadStatusNow');
  await flush();
  await viewer.viewer('navigateTab', 'reconstruccion');
  await flush();
  return { viewer, calls, pane: viewer.window.document.getElementById('pane-reconstruccion') };
}

const button = (doc, tab) => Array.from(doc.querySelectorAll('.tab-nav__btn'))
  .find(b => (b.getAttribute('onclick') || '').includes(`'${tab}'`));

test('the tab shows the type, the tree with its unclear areas and the section states', async (t) => {
  const { viewer, pane } = await opened(t);
  assert.equal(button(viewer.window.document, 'reconstruccion').textContent, 'Reconstrucción');
  const type = pane.querySelector('[data-rc="tipo"]').textContent;
  assert.match(type, /SGR/);
  assert.match(type, /80 %/);
  assert.match(type, /insumos\/draft\/borrador\.pdf/);
  const tree = pane.querySelector('[data-rc="arbol"]');
  assert.match(tree.textContent, /La red no anticipa las <b>avenidas<\/b>\./, 'the tree text is escaped');
  assert.equal(tree.querySelector('b b, li b'), null);
  assert.match(tree.textContent, /cita de Sensores escasos\./);
  assert.match(tree.textContent, /No enuncia un objetivo general\./);
  const general = tree.querySelector('[data-area="objetivo_general"]');
  assert.equal(general.querySelector('.badge').textContent, 'no está claro en el borrador');
  assert.doesNotMatch(general.textContent, /:\s*No enuncia/, 'the reason does not follow a colon');
  assert.match(tree.querySelector('.rc-stale').textContent, /borrador cambió/);
  assert.deepEqual(Array.from(tree.querySelectorAll('[data-section]'), r => r.dataset.section + ':' + r.dataset.state),
    ['13_presupuesto:parcial', '14_cronograma_actividades:ausente']);
});

test('the score comes from the stage judge with etapa borrador', async (t) => {
  const { pane, calls } = await opened(t);
  assert.equal(pane.querySelector('[data-judge-avance-etapa]').dataset.judgeAvanceEtapa, 'borrador');
  assert.ok(calls.some(u => u.includes('/api/judge-avance?etapa=borrador')));
  assert.match(pane.querySelector('.ja-intro').textContent, /el borrador reconstruido/);
});

test('the plan lists every item with its source and state, and the jurors show each point with its item', async (t) => {
  const { pane } = await opened(t);
  const plan = pane.querySelector('[data-rc="plan"]');
  assert.match(plan.textContent, /Ronda 1/);
  assert.match(plan.textContent, /Aprobado/);
  assert.deepEqual(Array.from(plan.querySelectorAll('[data-item]'), r => `${r.dataset.item}:${r.dataset.state}`),
    ['p1:aplicado', 'p2:abierto']);
  assert.match(plan.querySelector('[data-item="p1"]').textContent, /Justificar los <i>sensores<\/i>\./);
  const jurors = pane.querySelector('[data-rc="jurados"]');
  assert.match(jurors.textContent, /Ronda 2/);
  assert.match(jurors.textContent, /Evaluador A/);
  const points = jurors.querySelectorAll('[data-point]');
  assert.equal(points.length, 2);
  assert.match(points[0].textContent, /el presupuesto no justifica los sensores/);
  assert.match(points[0].textContent, /p1/);
  assert.match(points[0].textContent, /Se agregó\./);
  assert.match(points[1].textContent, /Sin ítem en el plan/);
});

test('the letter shows its file, the general clarification and the marked manuscript', async (t) => {
  const { pane } = await opened(t);
  const letter = pane.querySelector('[data-rc="carta"]');
  assert.match(letter.textContent, /redaccion\/respuesta\/ronda-2\/carta\.tex/);
  assert.match(letter.textContent, /La terminología se unificó\./);
  assert.match(letter.textContent, /redaccion\/main_cambios\.tex/);
  assert.match(letter.textContent, /sin compilar/);
});

test('an empty run names the command, and a failed read shows its error', async (t) => {
  const empty = { ok: true, run: 'x', disponible: false, borrador: null, tipo: null, arbol: null, vigente: null,
    plan: null, evaluaciones: null, carta: null, comando: '/propuesta-reconstruir', errores: [] };
  const { pane } = await opened(t, empty);
  assert.match(pane.querySelector('[data-rc-slot="body"]').textContent, /\/propuesta-reconstruir/);
  const failed = await opened(t, { ok: false, error: 'No hay una corrida activa seleccionada' });
  assert.match(failed.pane.textContent, /No hay una corrida activa/);
});

test('the language change redraws the panel in English', async (t) => {
  const { viewer, pane } = await opened(t);
  viewer.window.i18n.setLanguage('en');
  await flush();
  assert.match(pane.querySelector('[data-rc="plan"]').textContent, /Improvement plan/);
  assert.equal(button(viewer.window.document, 'reconstruccion').textContent, 'Reconstruction');
});
