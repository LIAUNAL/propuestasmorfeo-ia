/**
 * Botón «Presentación» del visor PDF: abre /presentacion en una pestaña nueva.
 */

import test from 'node:test';
import assert from 'node:assert/strict';

import { createViewerHarness } from './harness.mjs';

test('el visor tiene un botón Presentación que abre /presentacion', async (t) => {
  const viewer = await createViewerHarness({ numPages: 1 });
  t.after(() => viewer.dispose());
  const opened = [];
  viewer.window.open = (url, target) => { opened.push({ url: String(url), target }); return null; };

  const btn = viewer.document.getElementById('btnPresentacion');
  assert.ok(btn, 'existe el botón');
  assert.match(btn.textContent, /Presentación/);

  btn.click();
  assert.equal(opened.length, 1);
  assert.equal(opened[0].url, '/presentacion');
  assert.equal(opened[0].target, '_blank');
});

function thesisHarness(viewer, answer, status = 200) {
  const calls = [];
  const tab = { location: { href: 'about:blank' }, closed: false, close() { this.closed = true; } };
  const alerts = [];
  viewer.window.open = (url) => { calls.push(`open ${url}`); return tab; };
  viewer.window.alert = (text) => alerts.push(text);
  viewer.window.fetch = async (url, init) => {
    calls.push(`${(init && init.method) || 'GET'} ${String(url).split('?')[0]}`);
    return { ok: status < 400, status, json: async () => answer };
  };
  return { calls, tab, alerts };
}

test('«Presentación tesis» construye el archivo y lo muestra en la pestaña que abrió', async (t) => {
  const viewer = await createViewerHarness({ numPages: 1 });
  t.after(() => viewer.dispose());
  const btn = viewer.document.getElementById('btnPresentacionTesis');
  assert.ok(btn, 'existe el botón');
  assert.match(btn.textContent, /Presentación tesis/);
  const { calls, tab } = thesisHarness(viewer, { ok: true, estado: 'borrador', diapositivas: 29 });

  await viewer.viewer('openThesisDeck');

  // The tab opens with the click, before the request, or the browser blocks it.
  const own = calls.filter((c) => /open|thesis/.test(c));
  assert.deepEqual(own, ['open about:blank', 'POST /api/presentation/thesis/build']);
  assert.equal(tab.location.href, '/presentacion/tesis');
  assert.equal(btn.disabled, false);
});

test('si no se puede construir, cierra la pestaña y muestra el motivo', async (t) => {
  const viewer = await createViewerHarness({ numPages: 1 });
  t.after(() => viewer.dispose());
  const { tab, alerts } = thesisHarness(viewer, { ok: false, error: 'falta el manuscrito' }, 422);

  await viewer.viewer('openThesisDeck');

  assert.equal(tab.closed, true);
  assert.match(alerts[0], /falta el manuscrito/);
  assert.equal(viewer.document.getElementById('btnPresentacionTesis').disabled, false);
});
