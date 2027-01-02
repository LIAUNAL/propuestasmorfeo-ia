// Draws the GitHub screens that cannot be captured: the form, the scopes and the
// new token of "Connect GitHub" sit behind "Confirm access", and a real token must
// never be on screen; the Pages settings belong to the owner of the repository; and
// the public page of the proposal was never published. They are recreations, and
// say so.
//
//   PLAYWRIGHT=<dir with node_modules/playwright> node docs/guia/github-screens.mjs
//
// GitHub's own words are the same in both languages; only the label is not. Each
// screen is saved in shots/en/ and shots/, and the box of every `data-mark`
// element goes to shots.js, like the captures of capture.mjs. The labels follow
// "Managing your personal access tokens" and "Configuring a publishing source for
// your GitHub Pages site" in GitHub's documentation.
import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { readBoxes, writeBoxes } from './boxes.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const { chromium } = createRequire(join(process.env.PLAYWRIGHT, 'x.js'))('playwright');
const W = 1200, H = 720, SCALE = 1.6, USER = 'amalvarezme';

const CSS = `
* { box-sizing: border-box; margin: 0; } body { width: ${W}px; height: ${H}px; overflow: hidden; background: #0d1117; color: #f0f6fc; font: 16px/1.45 system-ui, 'Segoe UI', Helvetica, Arial, sans-serif; }
.bar { height: 64px; background: #010409; border-bottom: 1px solid #3d444d; display: flex; align-items: center; justify-content: space-between; padding: 0 28px; font-weight: 600; }
.face { width: 36px; height: 36px; border-radius: 50%; background: #1f6feb; display: grid; place-items: center; font-size: 17px; font-weight: 700; }
.cols { display: grid; grid-template-columns: 300px 1fr; gap: 36px; padding: 28px 36px; } h1 { font-size: 23px; font-weight: 400; padding-bottom: 12px; border-bottom: 1px solid #3d444d; margin-bottom: 18px; }
.dim { color: #9198a1; font-size: 15px; } nav { display: grid; gap: 4px; align-content: start; } nav span { padding: 8px 12px; border-radius: 6px; } nav .on { background: #1f2329; box-shadow: -8px 0 0 -4px #1f6feb; } nav .sub { padding-left: 34px; } nav hr { border: 0; border-top: 1px solid #3d444d; margin: 8px 0; }
.btn { display: inline-block; border: 1px solid #3d444d; background: #212830; border-radius: 6px; padding: 8px 16px; font-weight: 600; } .go { background: #238636; border-color: #2ea043; }
.field { border: 1px solid #3d444d; background: #0d1117; border-radius: 6px; padding: 8px 12px; width: 440px; height: 42px; } label { display: block; font-weight: 600; margin: 0 0 6px; }
.scopes { border: 1px solid #3d444d; border-radius: 6px; } .scope { display: grid; grid-template-columns: 28px 230px 1fr; align-items: center; padding: 9px 14px; border-bottom: 1px solid #262c34; } .scope:last-child { border: 0; } .scope b { font-weight: 600; } .in { padding-left: 42px; }
.box { width: 17px; height: 17px; border: 1px solid #656c76; border-radius: 4px; display: grid; place-items: center; font-size: 13px; line-height: 1; } .box.y { background: #1f6feb; border-color: #1f6feb; }
.note { background: #12261e; border: 1px solid #2ea04366; border-radius: 6px; padding: 14px 16px; margin-bottom: 14px; } .token { font: 600 17px ui-monospace, 'DejaVu Sans Mono', monospace; display: flex; align-items: center; gap: 14px; }
.tag { position: absolute; right: 16px; bottom: 12px; color: #9198a1; font-size: 13px; background: #0d1117; padding: 2px 8px; border: 1px solid #3d444d; border-radius: 99px; }`;

const bar = `<div class="bar"><span>GitHub</span><span style="display:flex;gap:14px;align-items:center">${USER}<span class="face" data-mark="face">A</span></span></div>`;
const dev = '<nav><span>GitHub Apps</span><span>OAuth Apps</span><span>Personal access tokens</span><span class="sub">Fine-grained tokens</span><span class="sub on" data-mark="side">Tokens (classic)</span></nav>';
const scope = (name, what, on, mark, inner) => `<div class="scope${inner ? ' in' : ''}"${mark ? ` data-mark="${mark}"` : ''}><span class="box${on ? ' y' : ''}">${on ? '✓' : ''}</span><b>${name}</b><span class="dim">${what}</span></div>`;

// The screens before the form are captures of a signed-in browser, with the
// account covered. They were taken by hand, so their boxes are written here.
const CAPTURED = {
  'gh-menu': { settings: [941, 391, 235, 31] },
  'gh-settings': { dev: [11, 495, 266, 32] },
  'gh-list': { side: [11, 214, 266, 31] },
  'gh-tokens': { classic: [482, 431, 293, 53] },
  'gh-confirm': { confirm: [398, 478, 405, 51] },
};

// Settings > Pages of a repository, before and after saving the branch.
const settings = '<nav><span>General</span><span>Collaborators</span><p class="dim" style="padding:12px 12px 2px;font-size:13px">Code, planning, and automation</p><span>Branches</span><span>Actions</span><span>Webhooks</span><span>Environments</span><span class="on" data-mark="side">Pages</span></nav>';
const pages = (repo, live) => `<div class="bar"><span>${USER} / ${repo}</span><span style="display:flex;gap:26px;align-items:center;font-weight:400">Code<span>Issues</span><b data-mark="settings">Settings</b><span class="face">A</span></span></div>
  <div class="cols">${settings}<div><h1>GitHub Pages</h1>${live ? `<div class="note" style="display:flex;justify-content:space-between;align-items:center" data-mark="live"><span>Your site is live at<br><b>https://${USER}.github.io/${repo}/</b></span><span style="display:flex;gap:8px"><span class="btn" data-mark="visit">Visit site</span><span class="btn" data-mark="more">···</span></span></div>` : ''}
    <p style="font-weight:600;font-size:19px;margin:20px 0 14px">Build and deployment</p><label>Source</label><p style="margin-bottom:22px"><span class="btn" data-mark="source">Deploy from a branch ▾</span></p>
    <label>Branch</label><p style="display:flex;gap:10px"><span style="display:flex;gap:10px" data-mark="branch"><span class="btn">main ▾</span><span class="btn">/ (root) ▾</span></span><span class="btn" data-mark="save">Save</span></p>
    <p class="dim" style="margin-top:14px">Your GitHub Pages site is built from the main branch.</p></div></div>`;
// The page the agent prepares for the applied-AI example. It repeats what the
// guide already shows of that proposal, without people or amounts.
const SITE = {
  en: ['An ecosystem of AI agents for deeper learning in engineering', 'Research proposal · Public summary', 'The problem', 'Engineering students adopt generative AI quickly, but the depth of their learning does not grow at the same pace.',
    'Three objectives', ['Follow motivation continuously while the student works with the AI.', 'Give feedback that diagnoses the technical argument.', 'Keep tutoring continuous along the course.'], 'Slides', 'Map of the literature'],
  es: ['Un ecosistema de agentes de IA para un aprendizaje más profundo en ingeniería', 'Propuesta de investigación · Resumen público', 'El problema', 'Los estudiantes de ingeniería adoptan la IA generativa con rapidez, pero su aprendizaje profundo no aumenta en la misma medida.',
    'Tres objetivos', ['Seguir la motivación de forma continua mientras el estudiante trabaja con la IA.', 'Dar una retroalimentación que diagnostique el argumento técnico.', 'Sostener la tutoría a lo largo del curso.'], 'Diapositivas', 'Mapa de la literatura'],
};
const REPO = { en: 'agent-ecosystem-page', es: 'pagina-ecosistema' };
const site = ([title, kind, problem, text, objectives, list, slides, map]) => `<div style="background:#f8fafc;color:#0f172a;height:${H}px;padding:56px 130px"><p style="color:#0369a1;font-weight:600">${kind}</p><p style="font-size:40px;font-weight:700;line-height:1.2;margin:10px 0 26px" data-mark="title">${title}</p>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px">${[[problem, `<p>${text}</p>`], [objectives, `<ol style="padding-left:20px;display:grid;gap:8px">${list.map((x) => `<li>${x}</li>`).join('')}</ol>`]].map(([h, b]) => `<div style="background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:22px 24px;font-size:18px"><p style="font-weight:700;font-size:21px;margin-bottom:10px">${h}</p>${b}</div>`).join('')}</div>
  <p style="margin-top:28px;display:flex;gap:14px" data-mark="links">${[slides, map].map((x) => `<span style="border:1px solid #0369a1;color:#0369a1;border-radius:8px;padding:10px 18px;font-weight:600">${x}</span>`).join('')}</p></div>`;

const SCREENS = {
  site: (lang) => site(SITE[lang]),
  'gh-pages': (lang) => pages(REPO[lang]), 'gh-live': (lang) => pages(REPO[lang], true),
  't-gh-pages': pages('pagina-tesis-desempleo'), 't-gh-live': pages('pagina-tesis-desempleo', true),
  'gh-form': `${bar}<div class="cols">${dev}<div><h1>New personal access token (classic)</h1><label>Note</label><div class="field" data-mark="note">morfeo</div><p class="dim" style="margin:6px 0 20px">What’s this token for?</p>
    <label>Expiration</label><div class="field" style="width:260px" data-mark="exp">90 days ▾</div><p style="font-weight:600;margin:24px 0 8px">Select scopes</p><div class="scopes">${scope('repo', 'Full control of private repositories')}${scope('repo:status', 'Access commit status', 0, '', 1)}${scope('public_repo', 'Access public repositories', 0, '', 1)}</div></div></div>`,
  'gh-scopes': `${bar}<div class="cols">${dev}<div><p style="font-weight:600;margin:0 0 8px">Select scopes</p><div class="scopes">${scope('repo', 'Full control of private repositories', 1, 'repo')}${scope('workflow', 'Update GitHub Action workflows', 1, 'workflow')}${scope('write:packages', 'Upload packages to GitHub Package Registry')}${scope('admin:org', 'Full control of orgs and teams')}${scope('read:org', 'Read org and team membership', 1, 'org', 1)}${scope('gist', 'Create gists', 1, 'gist')}${scope('user', 'Update ALL user data')}${scope('delete_repo', 'Delete repositories')}</div>
    <p style="margin-top:22px;display:flex;gap:14px"><span class="btn go" data-mark="go">Generate token</span><span class="btn">Cancel</span></p></div></div>`,
  'gh-token': `${bar}<div class="cols">${dev}<div><h1>Personal access tokens (classic)</h1><div class="note">Make sure to copy your personal access token now. You won’t be able to see it again!</div><div class="note token" data-mark="token">✓ ghp_••••••••••••••••••••••••<span class="btn" style="font-size:15px" data-mark="copy">Copy</span></div>
    <div class="scopes"><div style="padding:14px 16px;display:flex;justify-content:space-between;align-items:center"><span><b>morfeo</b><br><span class="dim">gist, read:org, repo, workflow</span></span><span class="btn" style="color:#f85149" data-mark="delete">Delete</span></div></div></div></div>`,
};

const browser = await chromium.launch({ channel: 'chrome' });
const page = await (await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: SCALE })).newPage();
const file = join(HERE, 'shots.js');
const boxes = readBoxes(file);
Object.assign(boxes.SHOTS, CAPTURED);
mkdirSync(join(HERE, 'shots', 'en'), { recursive: true });
for (const [lang, label, folder, found] of [['en', 'Recreation', join('shots', 'en'), boxes.SHOTS_EN], ['es', 'Recreación', 'shots', boxes.SHOTS]]) {
  for (const [id, body] of Object.entries(SCREENS)) {
    await page.setContent(`<!doctype html><html lang="en"><style>${CSS}</style><body>${typeof body === 'function' ? body(lang) : body}<span class="tag">${label}</span></body></html>`);
    found[id] = await page.evaluate(() => Object.fromEntries([...document.querySelectorAll('[data-mark]')].map((e) => { const r = e.getBoundingClientRect(); return [e.dataset.mark, [r.x, r.y, r.width, r.height].map(Math.round)]; })));
    const png = (await page.screenshot()).toString('base64');
    const webp = await page.evaluate(async (data) => {
      const img = new Image(); img.src = `data:image/png;base64,${data}`; await img.decode();
      const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; c.getContext('2d').drawImage(img, 0, 0);
      return c.toDataURL('image/webp', 0.86).split(',')[1];
    }, png);
    writeFileSync(join(HERE, folder, `${id}.webp`), Buffer.from(webp, 'base64'));
  }
}
await browser.close();
writeBoxes(file, boxes);
