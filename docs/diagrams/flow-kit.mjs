/**
 * Shared pieces of the Archify flow diagrams (`morfeo-flow.build.mjs` and
 * `tesis-flow.build.mjs`): node, edge and source helpers, the grid document and
 * the render step.
 *
 * Every cited line range is looked up in the files of REVISION, a published
 * commit, because Archify checks the evidence against those bytes and the links
 * of the diagram point to them. Move REVISION forward when the sources change.
 *
 * The graph is written once, in Spanish. The English version is the same graph
 * with every visible text looked up in `locales/en.json`.
 */
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { execFileSync, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

export const REPO = fileURLToPath(new URL('../../', import.meta.url)).replace(/\/$/, '');
export const REVISION = '7e284efdeae8e87049817b9cda492ed3fb818815';

const git = (...args) => execFileSync('git', ['-C', REPO, ...args], { encoding: 'utf8', maxBuffer: 1 << 26 });
const cache = new Map();
const linesOf = (file) => {
  if (!cache.has(file)) cache.set(file, git('show', `${REVISION}:${file}`).trimEnd().split('\n'));
  return cache.get(file);
};

/** Lines [line, end_line] of a file, clamped to its length. */
export const S = (file, line = 1, end = line + 30) => [{ path: file, line, end_line: Math.min(end, linesOf(file).length) }];

/** The passage that starts at the first line matching `pattern`; it throws when nothing matches. */
export const at = (file, pattern, span = 12) => {
  const index = linesOf(file).findIndex((line) => pattern.test(line));
  if (index < 0) throw new Error(`${file} has no line matching ${pattern} at ${REVISION}`);
  return S(file, index + 1, index + span);
};

export const A = (name) => S(`.claude/agents/${name}.md`, 1, 1e6);
export const K = (name) => S(`.claude/skills/${name}/SKILL.md`, 1, 30);
export const AGENT_COUNT = git('ls-tree', '--name-only', REVISION, '.claude/agents/').trim().split('\n').length;

export const n = (id, lane, col, type, label, sublabel, sources) => ({ id, lane, col, type, label, sublabel, sources });
export const e = (from, to, label, extra = {}) => ({ id: `${from}-${to}`, from, to, ...(label ? { label } : {}), ...extra });
export const main = { variant: 'emphasis' };
export const gate = { variant: 'security' };

/** The Archify document: one grid row per lane, five columns. */
export function flowDocument({ title, output, lanes, nodes, edges, cards }) {
  const row = Object.fromEntries(lanes.map(([id], i) => [id, i]));
  return {
    schema_version: 1,
    diagram_type: 'architecture',
    meta: {
      title,
      quality_profile: 'showcase',
      feedback_links: false,
      output,
      repository: {
        url: 'https://github.com/LIAUNAL/propuestasmorfeo-ia',
        provider: 'github',
        link_mode: 'web',
        revision: REVISION,
      },
      legend: {
        mode: 'auto',
        entries: {
          frontend: { label: 'Comando CLI / UI' },
          backend: { label: 'Subagente Especializado' },
          messagebus: { label: 'Script Determinista' },
          security: { label: 'Gate de Revisión (Humano / Revisor)' },
          database: { label: 'Artefacto en Disco' },
          external: { label: 'Skill / Servicio Externo' },
        },
      },
    },
    layout: { mode: 'grid', origin: [40, 48], cols: 5, cellW: 186, cellH: 58, gapX: 24, gapY: 58 },
    components: nodes.map(({ lane, ...rest }) => ({ ...rest, row: row[lane], size: [186, 58] })),
    boundaries: lanes.map(([id, label]) => ({
      kind: 'region', label, wraps: nodes.filter((x) => x.lane === id).map((x) => x.id),
    })),
    connections: edges,
    cards,
  };
}

/** The texts the purpose popup adds to the Archify viewer. */
const UI = { heading: 'Propósito de la etapa y caja', purpose: 'Propósito', stage: 'ETAPA' };

/**
 * The English copy of a diagram: every visible text is replaced by its entry in
 * `table`; ids, sources and geometry are kept. It throws, naming them all, when
 * a text has no entry.
 */
function translate(doc, purposes, table) {
  const missing = new Set();
  const t = (text) => {
    if (Object.hasOwn(table, text)) return table[text];
    missing.add(text);
    return text;
  };
  const english = {
    doc: {
      ...doc,
      meta: {
        ...doc.meta,
        title: t(doc.meta.title),
        locale: 'en',
        output: doc.meta.output.replace(/\.html$/, '.en.html'),
        legend: {
          ...doc.meta.legend,
          entries: Object.fromEntries(Object.entries(doc.meta.legend.entries)
            .map(([type, entry]) => [type, { ...entry, label: t(entry.label) }])),
        },
      },
      components: doc.components.map((c) => ({ ...c, label: t(c.label), sublabel: t(c.sublabel) })),
      boundaries: doc.boundaries.map((b) => ({ ...b, label: t(b.label) })),
      connections: doc.connections.map((c) => (c.label ? { ...c, label: t(c.label) } : c)),
      cards: doc.cards.map((c) => ({ ...c, title: t(c.title), items: c.items.map(t) })),
    },
    purposes: Object.fromEntries(Object.entries(purposes)
      .map(([id, p]) => [id, { title: t(p.title), line1: t(p.line1), line2: t(p.line2) }])),
    ui: Object.fromEntries(Object.entries(UI).map(([key, text]) => [key, t(text)])),
  };
  if (missing.size) {
    throw new Error(`texts without a translation in locales/en.json:\n${JSON.stringify([...missing], null, 2)}`);
  }
  return english;
}

export function enhanceHtml(htmlPath, nodePurposes, ui = UI) {
  if (!fs.existsSync(htmlPath)) return false;
  let html = fs.readFileSync(htmlPath, 'utf8');

  const styleMarker = '/* Morfeo Node Purpose Styling */';
  if (!html.includes(styleMarker)) {
    const customCss = `
    ${styleMarker}
    .semantic-passport-purpose {
      margin-top: 0.65rem;
      padding: 0.6rem 0.8rem;
      background: rgba(15, 23, 42, 0.92);
      border: 1px solid rgba(56, 189, 248, 0.35);
      border-left: 3px solid #38bdf8;
      border-radius: 6px;
      font-size: 0.75rem;
      line-height: 1.45;
      color: #f1f5f9;
      box-shadow: 0 4px 14px rgba(0, 0, 0, 0.45);
    }
    .semantic-passport-purpose-title {
      display: block;
      font-size: 0.625rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: #38bdf8;
      margin-bottom: 0.35rem;
    }
    .semantic-passport-purpose-line1 {
      margin: 0 0 0.25rem 0;
      font-weight: 500;
      color: #f8fafc;
      white-space: normal;
    }
    .semantic-passport-purpose-line2 {
      margin: 0;
      color: #94a3b8;
      white-space: normal;
    }
    `;
    html = html.replace('</style>', `${customCss}\n  </style>`);
  }

  const scriptMarker = 'id="morfeo-purpose-enhancer"';
  const enhancerScript = `
  <script ${scriptMarker}>
  (function () {
    const NODE_PURPOSES = ${JSON.stringify(nodePurposes, null, 2)};

    function escHtml(str) {
      return String(str || '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
    }

    function updatePurposeForNode(id, el) {
      const p = NODE_PURPOSES[id];
      if (!p) return;

      const chip = document.getElementById('focus-chip');
      if (chip) {
        let purposeBox = document.getElementById('focus-purpose-box');
        if (!purposeBox) {
          purposeBox = document.createElement('div');
          purposeBox.id = 'focus-purpose-box';
          purposeBox.className = 'semantic-passport-purpose';
          const copyContainer = chip.querySelector('.relationship-lens-copy');
          if (copyContainer) {
            copyContainer.appendChild(purposeBox);
          }
        }
        purposeBox.innerHTML = \`
          <span class="semantic-passport-purpose-title">${ui.heading}</span>
          <div class="semantic-passport-purpose-desc">
            <p class="semantic-passport-purpose-line1">\${escHtml(p.line1)}</p>
            <p class="semantic-passport-purpose-line2">\${escHtml(p.line2)}</p>
          </div>
        \`;
        purposeBox.style.display = 'block';
      }

      try {
        if (window.parent && window.parent !== window) {
          const laneAttr = el ? el.getAttribute('data-node-context') : '';
          window.parent.postMessage({
            type: 'archify-node-selected',
            id: id,
            title: p.title,
            line1: p.line1,
            line2: p.line2,
            lane: laneAttr || '${ui.stage}'
          }, '*');
        }
      } catch (_) {}
    }

    document.querySelectorAll('g[data-node-id]').forEach(function (g) {
      const id = g.getAttribute('data-node-id');
      const p = NODE_PURPOSES[id];
      if (p) {
        // The viewer removes the native titles when it loads (seen in Archify 3.5).
        let titleEl = g.querySelector('title');
        if (!titleEl) {
          titleEl = document.createElementNS('http://www.w3.org/2000/svg', 'title');
          g.insertBefore(titleEl, g.firstChild);
        }
        titleEl.textContent = \`\${p.title}\\n\\n${ui.purpose}:\\n• \${p.line1}\\n• \${p.line2}\`;
        g.addEventListener('click', function () {
          setTimeout(function () { updatePurposeForNode(id, g); }, 20);
        });
        g.addEventListener('keydown', function (ev) {
          if (ev.key === 'Enter' || ev.key === ' ') {
            setTimeout(function () { updatePurposeForNode(id, g); }, 20);
          }
        });
      }
    });

    const focusIdEl = document.getElementById('focus-id');
    if (focusIdEl) {
      const obs = new MutationObserver(function () {
        const activeId = focusIdEl.textContent.trim();
        if (activeId && NODE_PURPOSES[activeId]) {
          const g = document.querySelector('g[data-node-id="' + activeId + '"]');
          updatePurposeForNode(activeId, g);
        }
      });
      obs.observe(focusIdEl, { childList: true, characterData: true, subtree: true });
    }
  })();
  </script>`;

  if (html.includes(scriptMarker)) {
    const regex = new RegExp('<script id="morfeo-purpose-enhancer">[\\s\\S]*?<\\/script>');
    html = html.replace(regex, enhancerScript.trim());
  } else {
    html = html.replace('</body>', `${enhancerScript}\n</body>`);
  }

  fs.writeFileSync(htmlPath, html, 'utf8');
  console.log(`enhanced: ${htmlPath} with node purpose popups`);
  return true;
}

/**
 * Write the Spanish and English candidates and, unless another path was asked
 * for on the command line, render both with Archify, add the purposes and copy
 * them to the dashboard.
 */
export function buildFlow({ doc, purposes, candidate, html }) {
  const missing = doc.components.filter((c) => !purposes[c.id]).map((c) => c.id);
  if (missing.length) throw new Error(`nodes without a purpose: ${missing.join(', ')}`);
  const table = JSON.parse(fs.readFileSync(path.join(REPO, 'docs/diagrams/locales/en.json'), 'utf8'));
  const english = translate(doc, purposes, table);
  const out = path.resolve(process.argv[2] || path.join(REPO, 'docs/diagrams', candidate));
  const variants = [
    { doc, purposes, ui: UI, out, html },
    { ...english, out: out.replace(/(\.json)?$/, '.en.json'), html: html.replace(/\.html$/, '.en.html') },
  ];
  fs.mkdirSync(path.dirname(out), { recursive: true });
  for (const v of variants) {
    fs.writeFileSync(v.out, JSON.stringify(v.doc, null, 2));
    console.log(`candidate: ${v.out}`);
  }
  if (process.argv[2]) return;
  const archify = path.resolve(os.homedir(), '.claude/skills/archify/bin/archify.mjs');
  if (!fs.existsSync(archify)) {
    console.warn(`Archify binary not found at ${archify}; skipping the render.`);
    return;
  }
  for (const v of variants) {
    const target = path.join(REPO, 'docs/diagrams', v.html);
    const res = spawnSync('node', [archify, 'render', 'architecture', v.out, target, '--repo-root', REPO], { stdio: 'inherit' });
    if (res.status !== 0) {
      console.error(`Archify render failed with exit code ${res.status}`);
      process.exitCode = 1;
      return;
    }
    enhanceHtml(target, v.purposes, v.ui);
    fs.copyFileSync(target, path.join(REPO, 'src/morfeo/dashboard/static', v.html));
  }
}
