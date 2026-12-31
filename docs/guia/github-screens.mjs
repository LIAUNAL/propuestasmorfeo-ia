// Draws the GitHub screens of the chapter "Connect GitHub" that cannot be
// captured: the form, the scopes and the new token sit behind "Confirm access",
// and a real token must never be on screen. They are recreations, and say so.
//
//   PLAYWRIGHT=<dir with node_modules/playwright> node docs/guia/github-screens.mjs
//
// GitHub's own words are the same in both languages; only the label is not. Each
// screen is saved in shots/en/ and shots/, and the box of every `data-mark`
// element goes to shots.js, like the captures of capture.mjs. The labels follow
// "Managing your personal access tokens" in GitHub's documentation.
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

const SCREENS = {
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
for (const [label, folder, found] of [['Recreation', join('shots', 'en'), boxes.SHOTS_EN], ['Recreación', 'shots', boxes.SHOTS]]) {
  for (const [id, body] of Object.entries(SCREENS)) {
    await page.setContent(`<!doctype html><html lang="en"><style>${CSS}</style><body>${body}<span class="tag">${label}</span></body></html>`);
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
