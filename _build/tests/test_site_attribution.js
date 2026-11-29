// node _build/tests/test_site_attribution.js
// Exercises js/site.js in a vm with a fake cookie jar: source derivation, page
// slug, first-touch rules, and the submit payload shape. No browser needed.
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const assert = require('assert');

const SRC = fs.readFileSync(path.join(__dirname, '..', '..', 'js', 'site.js'), 'utf8');

function makeJar() {
  const jar = {};
  return {
    jar,
    get cookie() { return Object.entries(jar).map(([k, v]) => k + '=' + v).join('; '); },
    set cookie(str) {
      const [pair, ...attrs] = str.split(';');
      const i = pair.indexOf('=');
      const k = pair.slice(0, i), v = pair.slice(i + 1);
      const ma = attrs.map(a => a.trim()).find(a => a.startsWith('max-age='));
      if (ma && Number(ma.split('=')[1]) <= 0) delete jar[k]; else jar[k] = v;
    },
  };
}

// Load site.js "on a page" with a given URL, sharing a cookie jar across loads.
function visit(url, jarObj) {
  const u = new URL(url);
  const listeners = {};
  let form = null;
  const doc = {
    get cookie() { return jarObj.cookie; },
    set cookie(v) { jarObj.cookie = v; },
    addEventListener() {},
    querySelector() { return null; },
    getElementById(id) { return id === 'lead' ? form : null; },
    documentElement: { classList: { add() {}, remove() {} } },
  };
  const ctx = {
    document: doc, location: { search: u.search, pathname: u.pathname, href: url },
    URLSearchParams, Date, Math, console, setTimeout,
    window: { innerWidth: 1200 },
  };
  ctx.window.location = ctx.location;
  vm.createContext(ctx);
  vm.runInContext(SRC, ctx);
  return ctx;
}

// Drive the real submit handler and capture the POST body.
async function submit(url, jarObj) {
  const u = new URL(url);
  let handler = null, posted = null;
  const field = v => ({ value: v });
  const form = {
    dataset: {}, style: {},
    name: field('Test Person'), phone: field('2505551234'), email: field('t@example.com'),
    address: field('1 Main St'), company: field(''),
    addEventListener(ev, fn) { if (ev === 'submit') handler = fn; },
    querySelector(sel) {
      const m = sel.match(/name="(\w+)"/);
      if (m) return { value: { reason: 'Pool and deck', timeframe: 'This season', town: 'Vernon' }[m[1]] || '' };
      if (sel === '[type="submit"]') return { disabled: false, insertAdjacentElement() {} };
      if (sel === '.fc-submit-error') return { classList: { add() {}, remove() {} } };
      return null;
    },
    reportValidity() {},
  };
  const doc = {
    get cookie() { return jarObj.cookie; },
    set cookie(v) { jarObj.cookie = v; },
    addEventListener() {}, querySelector() { return null; },
    getElementById(id) {
      if (id === 'lead') return form;
      return { addEventListener() {}, scrollIntoView() {}, classList: { add() {}, remove() {} } };
    },
    documentElement: { classList: { add() {}, remove() {} } },
  };
  const ctx = {
    document: doc, location: { search: u.search, pathname: u.pathname, href: url },
    URLSearchParams, Date, Math, console, setTimeout, JSON,
    window: { innerWidth: 1200 },
    gtag() {}, fbq() {},
    fetch: async (_u, opts) => { posted = JSON.parse(opts.body); return { ok: true, json: async () => ({ status: 'ok', contact_id: 'c1' }) }; },
  };
  vm.createContext(ctx);
  vm.runInContext(SRC, ctx);
  assert.ok(handler, 'submit handler registered');
  await handler.call(form, { preventDefault() {} });
  return posted;
}

const results = [];
function t(name, fn) { results.push([name, fn]); }

// ---- pure helpers
const H = visit('https://x.ca/', makeJar());
t('gclid -> google-ads', () => assert.strictEqual(H.ceDeriveSource({ gclid: 'a' }), 'google-ads'));
t('wbraid -> google-ads', () => assert.strictEqual(H.ceDeriveSource({ wbraid: 'a' }), 'google-ads'));
t('gbraid -> google-ads', () => assert.strictEqual(H.ceDeriveSource({ gbraid: 'a' }), 'google-ads'));
t('fbclid -> meta-ads', () => assert.strictEqual(H.ceDeriveSource({ fbclid: 'a' }), 'meta-ads'));
for (const s of ['fb', 'facebook', 'ig', 'instagram', 'meta', 'Facebook'])
  t(`utm_source=${s} -> meta-ads`, () => assert.strictEqual(H.ceDeriveSource({ utm_source: s }), 'meta-ads'));
t('gclid beats fbclid', () => assert.strictEqual(H.ceDeriveSource({ gclid: 'g', fbclid: 'f' }), 'google-ads'));
t('gbp', () => assert.strictEqual(H.ceDeriveSource({ utm_source: 'googlebusinessprofile' }), 'gbp'));
t('google/cpc without gclid (iOS LTP) -> google-ads', () => assert.strictEqual(H.ceDeriveSource({ utm_source: 'google', utm_medium: 'cpc' }), 'google-ads'));
t('other utm_source passes through', () => assert.strictEqual(H.ceDeriveSource({ utm_source: 'newsletter' }), 'newsletter'));
t('nothing -> website', () => assert.strictEqual(H.ceDeriveSource({}), 'website'));
t('root -> index', () => assert.strictEqual(H.cePageSlug('/'), 'index'));
t('index.html -> index', () => assert.strictEqual(H.cePageSlug('/index.html'), 'index'));
t('lp-pools.html -> lp-pools', () => assert.strictEqual(H.cePageSlug('/lp-pools.html'), 'lp-pools'));
t('dir with trailing slash', () => assert.strictEqual(H.cePageSlug('/pools/'), 'pools'));

// ---- first-touch / overwrite rules
t('paid click cookies the full set; bare visit keeps it', () => {
  const j = makeJar();
  visit('https://x.ca/lp-pools.html?gclid=G1&utm_source=google&utm_medium=cpc&utm_campaign=24128018527&utm_content=111&utm_term=pool%20builder&matchtype=p&ad_id=999', j);
  visit('https://x.ca/contact.html', j);           // bare visit
  assert.strictEqual(j.jar._gclid, 'G1');
  assert.strictEqual(decodeURIComponent(j.jar._utm_term), 'pool builder');
  assert.strictEqual(j.jar._ce_src, 'google-ads');
  assert.strictEqual(j.jar._ad_id, '999');
});
t('new Meta click replaces the set, keeps gclid cookie', () => {
  const j = makeJar();
  visit('https://x.ca/lp-pools.html?gclid=G1&utm_source=google&utm_medium=cpc&utm_term=kw', j);
  visit('https://x.ca/lp-pools.html?fbclid=F1&utm_source=facebook&utm_campaign=CE%20%7C%20Pools&ad_id=123&adset_id=456&campaign_id=789', j);
  assert.strictEqual(j.jar._ce_src, 'meta-ads');
  assert.strictEqual(j.jar._utm_term, undefined, 'stale Google keyword cleared');
  assert.strictEqual(decodeURIComponent(j.jar._utm_campaign), 'CE | Pools');
  assert.strictEqual(j.jar._fbclid, 'F1');
  assert.strictEqual(j.jar._gclid, 'G1', 'click-id cookie untouched');
});

// ---- payload
async function payloadTests() {
  {
    const j = makeJar();
    visit('https://x.ca/lp-pools.html?gclid=G1&utm_source=google&utm_medium=cpc&utm_campaign=24128018527&utm_content=111&utm_term=pool%20builder%20kelowna&matchtype=e&ad_id=999', j);
    const p = await submit('https://x.ca/lp-pools.html', j);
    assert.strictEqual(p.source, 'google-ads', 'google click on lp- page is NOT meta-lp');
    assert.strictEqual(p.page, 'lp-pools');
    assert.strictEqual(p.utm_term, 'pool builder kelowna');
    assert.strictEqual(p.matchtype, 'e');
    assert.strictEqual(p.ad_id, '999');
    assert.strictEqual(p.gclid, 'G1');
    for (const k of ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'utm_id', 'ad_id', 'adset_id', 'campaign_id', 'adgroup_id', 'keyword', 'matchtype', 'fbclid'])
      assert.ok(k in p, 'payload carries ' + k);
    console.log('ok  - payload: Google click on lp-pools');
  }
  {
    const j = makeJar();
    visit('https://x.ca/?fbclid=F9&utm_source=facebook&utm_medium=paid_social', j);
    const p = await submit('https://x.ca/', j);
    assert.strictEqual(p.source, 'meta-ads');
    assert.strictEqual(p.page, 'index', 'root reports index, not lp');
    assert.strictEqual(p.fbclid, 'F9');
    assert.ok(/^fb\.1\.\d+\.F9$/.test(p.fbc));
    console.log('ok  - payload: Meta click on root');
  }
  {
    // visitor cookied by the OLD site.js: raw _gclid + raw utm, no _ce_src
    const j = makeJar();
    j.jar._gclid = 'OLD'; j.jar._utm_source = 'google';
    const p = await submit('https://x.ca/lp-outdoor-living.html', j);
    assert.strictEqual(p.source, 'google-ads');
    assert.strictEqual(p.utm_source, 'google');
    console.log('ok  - payload: legacy cookies derive google-ads');
  }
  {
    // Codex S1: an id-only URL keeps the id (channel stays website)
    const j = makeJar();
    const p = await submit('https://x.ca/lp-pools.html?ad_id=888', j);
    assert.strictEqual(p.ad_id, '888');
    assert.strictEqual(p.source, 'website');
    const q = await submit('https://x.ca/lp-pools.html?utm_source=google&utm_medium=cpc&ad_id=777', makeJar());
    assert.strictEqual(q.source, 'google-ads');
    assert.strictEqual(q.ad_id, '777');
    console.log('ok  - payload: ad_id-only URL keeps the id');
  }
  {
    // Codex round 2: an ID-only visit after a Google visit does not inherit google-ads
    const j = makeJar();
    await submit('https://x.ca/lp-pools.html?gclid=G1&utm_source=google&utm_medium=cpc&ad_id=777', j);
    const b = await submit('https://x.ca/lp-pools.html?ad_id=888', j);
    assert.strictEqual(b.source, 'website');
    assert.strictEqual(b.ad_id, '888');
    assert.strictEqual(b.utm_source, '', 'stored google utm dropped');
    assert.strictEqual(b.gclid, 'G1', 'click-id cookie kept for platform matching');
    console.log('ok  - payload: ID-only after Google is website, set rebuilt');
  }
  {
    const j = makeJar();
    const p = await submit('https://x.ca/pools.html', j);
    assert.strictEqual(p.source, 'website');
    assert.strictEqual(p.utm_content, '');
    console.log('ok  - payload: organic visit = website');
  }
}

(async () => {
  let pass = 0, fail = 0;
  for (const [name, fn] of results) {
    try { fn(); pass++; console.log('ok  - ' + name); }
    catch (e) { fail++; console.log('FAIL- ' + name + ': ' + e.message); }
  }
  try { await payloadTests(); pass += 6; }
  catch (e) { fail++; console.log('FAIL- payload: ' + e.message); }
  console.log(`\n${pass} passed, ${fail} failed`);
  process.exit(fail ? 1 : 0);
})();
