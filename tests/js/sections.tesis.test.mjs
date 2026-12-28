/**
 * Sections panel in the thesis flow: «Ver» shows the block of the thesis guide
 * for that file (GET /api/guide/tesis) and its links, never a proposal section.
 */

import test, { after } from 'node:test';
import assert from 'node:assert/strict';
import { JSDOM } from 'jsdom';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { DASHBOARD_STATIC, readDashboardHtml } from './harness.mjs';

const PANEL = readFileSync(path.join(DASHBOARD_STATIC, 'tesis-panel.js'), 'utf8');

const INDEX = readDashboardHtml();
const GUIDE = {
  ok: true, source: 'guiaTesis_Agente.md',
  general: '1. **Inglés siempre.** El manuscrito.\n2. **Dos modalidades.** Propuesta y\n   final.',
  sections: {
    '52_problem_statement': { code: '§1.2', title: 'Problem Statement',
      body: 'Entre 900 y 1800 palabras.\n\n- el fenómeno: `x`;\n- la falla <script>x</script>:\n  por qué.\n\nCierra con la pregunta.' },
    '55_objectives': { code: '§2.2', title: 'Objectives', body: 'Uno general y tres específicos.' },
    '60_methodology': { code: '§5P', title: 'Methodology', body: 'Una sección por objetivo.' },
    '70_chapter': { code: '§5F', title: 'Chapters', body: 'Un capítulo por paper.' },
    '48_resumen': { code: '§0', title: '', body: '`48_resumen.tex`: en español.' },
  },
};

const windows = [];
after(() => windows.forEach(w => w.close()));
const tick = () => new Promise(resolve => setTimeout(resolve, 0));

async function openModal(secId, { flujo = 'tesis', modalidad = 'propuesta', guide = GUIDE, lang } = {}) {
  const calls = [];
  const dom = new JSDOM(INDEX, {
    runScripts: 'dangerously', pretendToBeVisual: true, url: 'http://localhost:8000/',
    beforeParse(window) {
      window.fetch = (url) => {
        calls.push(String(url));
        const body = String(url).startsWith('/api/guide/tesis') ? guide
          : { flujo, modalidad, gates: [], telemetria: [], pipeline_units: [],
              sections: [{ id: '48_resumen', title: 'Resumen', filename: '48_resumen.tex', words: 1, citations: 0, status: 'DRAFTING' }] };
        return Promise.resolve({ ok: true, json: () => Promise.resolve(body), text: () => Promise.resolve('') });
      };
      window.matchMedia = () => ({ matches: false, addListener() {}, removeListener() {} });
      window.requestAnimationFrame = (cb) => setTimeout(cb, 0);
    },
  });
  const { window } = dom;
  windows.push(window);
  window.eval(PANEL);
  for (let i = 0; i < 20; i++) await tick();
  if (lang) window.i18n.setLanguage(lang);
  await window.openSectionStructure(secId);
  for (let i = 0; i < 10; i++) await tick();
  const doc = window.document;
  return { window, calls, body: doc.getElementById('secModalBody'), title: doc.getElementById('secModalTitle').textContent,
    modal: doc.getElementById('sectionStructureModal') };
}

const linked = (body) => Array.from(body.querySelectorAll('.sec-node-card[onclick]'))
  .map(card => /'([^']+)'/.exec(card.getAttribute('onclick'))[1]);

test('a thesis section shows its own guide block, its links and the general directives, escaped', async () => {
  const { body, title, modal } = await openModal('52_problem_statement');
  assert.equal(title, '§1.2: Problem Statement');
  assert.ok(modal.classList.contains('active'));
  const guide = body.querySelector('[data-tesis-section="52_problem_statement"]');
  assert.equal(guide.querySelectorAll('li').length, 2);
  assert.match(guide.querySelectorAll('li')[1].textContent, /la falla <script>x<\/script>: por qué\./);
  assert.equal(guide.querySelector('script'), null);
  assert.equal(guide.querySelector('code').textContent, 'x');
  assert.equal(body.querySelectorAll('details li').length, 2);
  assert.ok(linked(body).includes('53_state_of_the_art') && linked(body).includes('55_objectives'));
  assert.doesNotMatch(body.textContent, /panel\.tesisPanel/);
});

test('the links follow the modality', async () => {
  const proposal = linked((await openModal('55_objectives', { modalidad: 'propuesta' })).body);
  assert.ok(proposal.includes('60_methodology') && !proposal.includes('70_chapter'), proposal.join());
  const final = linked((await openModal('55_objectives', { modalidad: 'final' })).body);
  assert.ok(final.includes('70_chapter') && !final.includes('60_methodology'), final.join());
});

test('every chapter opens the chapters block and a preliminary page keeps its own title', async () => {
  assert.equal((await openModal('73_chapter', { modalidad: 'final' })).title, '§5F: Chapters');
  assert.equal((await openModal('48_resumen')).title, '§0: Resumen');
});

test('without a block the panel says so instead of showing another section', async () => {
  const { body, title } = await openModal('62_schedule');
  assert.match(title, /62_schedule/);
  assert.match(body.textContent, /guiaTesis_Agente\.md no describe esta sección/);
  const base = await openModal('99_otra', { flujo: 'base' });
  assert.doesNotMatch(base.title, /Descripción del problema/);
  assert.match(base.title, /99_otra/);
});

test('the links are named in English when the dashboard is in English', async () => {
  const { body } = await openModal('52_problem_statement', { lang: 'en' });
  assert.match(body.textContent, /One specific objective per subproblem/);
  assert.doesNotMatch(body.textContent, /panel\.tesisPanel/);
});

test('the other flows never ask for the thesis guide', async () => {
  const { calls, title } = await openModal('03_descripcion_problema', { flujo: 'base' });
  assert.equal(calls.filter(u => u.startsWith('/api/guide/tesis')).length, 0);
  assert.match(title, /§3/);
});

test('a thesis hides the funding judge and the funding deck, and names itself', async () => {
  const shown = async (flujo, lang) => {
    const { window } = await openModal('48_resumen', { flujo, lang });
    const doc = window.document;
    const fold = doc.getElementById('previewJudgeFold');
    const hidden = (el) => !!el.closest('[hidden]');
    return { judge: !hidden(fold), deck: !hidden(doc.getElementById('btnPresentacion')),
      thesisDeck: !hidden(doc.getElementById('btnPresentacionTesis')),
      label: doc.getElementById('runTitleLabel').textContent, artifacts: doc.getElementById('artifactsTitle').textContent };
  };
  assert.deepEqual(await shown('tesis'), { judge: false, deck: false, thesisDeck: true, label: 'Tesis:', artifacts: 'Explorador de Artefactos de la Tesis' });
  assert.deepEqual(await shown('tesis', 'en'), { judge: false, deck: false, thesisDeck: true, label: 'Thesis:', artifacts: 'Thesis Artifact Explorer' });
  assert.deepEqual(await shown('base'), { judge: true, deck: true, thesisDeck: true, label: 'Propuesta:', artifacts: 'Explorador de Artefactos de la Propuesta' });
});
