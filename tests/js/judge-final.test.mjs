/**
 * judge-final.js: the «Juez final» block of the PDF preview for the base and
 * thesis flows (odd/tasks/juez-final-tesis.md, S12).
 */

import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';

import { JSDOM } from 'jsdom';

import { DASHBOARD_STATIC, flush, loadI18n } from './harness.mjs';

const SCRIPT = readFileSync(path.join(DASHBOARD_STATIC, 'judge-final.js'), 'utf8');

const ROUND = {
  ronda: 2, fecha: '2027-01-01', puntaje: 63, veredicto: 'cambios mayores', confianza: 4,
  resumen: 'Resumen <b>crudo</b> del documento.',
  fortalezas: ['Compara con líneas base.'], debilidades: ['Sin licencia.'],
  preguntas: ['¿Cuál es la línea base?'],
  criterios: [{
    id: 'metodologia', titulo: 'Metodología y validación', peso: 16, critico: true, nivel: 2,
    justificacion: 'No hay control de fuga.', evidencia: [{ seccion: '60_methodology', cita: 'we split the data at random' }], ausente: false,
  }],
  errores: [{ seccion: '57_data', cita: 'ten thousand samples', problema: 'La cifra no coincide.', verificacion: 'Se sumó la tabla.' }],
  revisiones: [{ id: 'R1', gravedad: 'mayor', seccion: '60_methodology', accion: 'Partir por sujeto.', agente: 'redactor' }],
  seguimiento: [{ id: 'R1', veredicto: 'parcial', evidencia: 'Sigue igual.' }],
  plan: [
    { id: 'objetivo:OE1', texto: 'Objetivo uno', estado: 'cambiado', citas: [], nota: 'Ahora dice otra cosa.' },
    { id: 'objetivo:OE2', texto: 'Objetivo cumplido', estado: 'cumplido', citas: [] },
  ],
};

const payload = (over = {}) => ({
  ok: true, run: 'demo', flujo: 'tesis', disponible: true, vigente: true, errores: [], evaluacion: ROUND,
  historial: [{ ronda: 1, fecha: '2026-12-30', puntaje: 40, veredicto: 'no lista' }], ...over,
});

const json = (body, status = 200) => ({ ok: status < 400, status, json: async () => body });

async function mountPage({ answer = () => json(payload()), lang = null } = {}) {
  const dom = new JSDOM('<!doctype html><html><body><div id="root"></div></body></html>', {
    runScripts: 'outside-only', url: 'http://localhost:8000/',
  });
  const { window } = dom;
  loadI18n(window, { lang });
  window.eval(SCRIPT);
  const calls = [];
  const prompts = [];
  const root = window.document.getElementById('root');
  const controller = window.JudgeFinal.mount(root, {
    fetch: async (url, init) => {
      calls.push({ url: String(url), method: (init && init.method) || 'GET' });
      if (String(url) === '/api/judge-final/run') return json({ ok: true, prompt: '/propuesta-juez-final' });
      return answer();
    },
    send: async (prompt) => { prompts.push(prompt); return true; },
  });
  await controller.refresh();
  return { window, root, controller, calls, prompts };
}

test('it shows every part of the round, escaped', async () => {
  const { root } = await mountPage();
  const text = root.textContent;
  for (const needle of ['63', 'Cambios mayores', 'Ronda 2', 'Metodología y validación', 'Nivel 2 de 4', 'peso 16',
    'crítico', 'No hay control de fuga.', 'we split the data at random', 'Compara con líneas base.', 'Sin licencia.',
    'La cifra no coincide.', 'Se sumó la tabla.', '¿Cuál es la línea base?', 'Partir por sujeto.', 'R1', 'Parcial',
    'Ahora dice otra cosa.', 'Ronda 1', '40/100']) {
    assert.ok(text.includes(needle), needle);
  }
  assert.ok(!text.includes('Objetivo cumplido'), 'only the plan gaps are listed');
  assert.ok(text.includes('<b>crudo</b>'), 'record text is shown as text');
  assert.equal(root.querySelector('.jf-body b'), null);
  assert.doesNotMatch(text, /manuscrito cambió/);
});

test('in English the labels follow the language and the record stays as written', async () => {
  const { root } = await mountPage({ lang: 'en' });
  const text = root.textContent;
  for (const needle of ['Major revision', 'Round 2', 'Level 2 of 4', 'weight 16', 'critical', 'Partial',
    'No hay control de fuga.']) {
    assert.ok(text.includes(needle), needle);
  }
  assert.doesNotMatch(text, /panel\.judgeFinal/);
});

test('a stale record and an unreadable one are announced', async () => {
  const stale = await mountPage({ answer: () => json(payload({ vigente: false })) });
  assert.match(stale.root.textContent, /manuscrito cambió/);
  const broken = await mountPage({ answer: () => json(payload({ evaluacion: null, disponible: false, errores: [{ codigo: 'json', archivo: 'artefactos/juez/final.json' }] })) });
  assert.match(broken.root.textContent, /artefactos\/juez\/final\.json/);
  const empty = await mountPage({ answer: () => json(payload({ evaluacion: null, disponible: false, historial: [] })) });
  assert.match(empty.root.textContent, /Aún no hay evaluación/);
});

test('the button types /propuesta-juez-final into the terminal', async () => {
  const { root, calls, prompts } = await mountPage();
  root.querySelector('button.jf-run').click();
  await flush(6);
  assert.ok(calls.some((c) => c.url === '/api/judge-final/run' && c.method === 'POST'));
  assert.deepEqual(prompts, ['/propuesta-juez-final']);
});
