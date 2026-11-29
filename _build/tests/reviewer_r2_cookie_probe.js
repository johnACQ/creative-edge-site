const fs = require('fs'), vm = require('vm'), path = require('path');
const helpers = fs.readFileSync('_build/tests/test_site_attribution.js', 'utf8').split('const results = [];')[0];
const probe = `
(async () => {
  const j = makeJar();
  const a = await submit('https://x.ca/lp-pools.html?gclid=G1&utm_source=google&utm_medium=cpc&ad_id=777', j);
  const b = await submit('https://x.ca/lp-pools.html?ad_id=888', j);
  const c = await submit('https://x.ca/lp-pools.html?ad_id=888', makeJar());
  for (const [name,p] of [['GOOGLE_CONTROL',a],['ID_ONLY_AFTER_GOOGLE',b],['ID_ONLY_FRESH',c]]) {
    console.log(name,JSON.stringify({source:p.source,ad_id:p.ad_id,gclid:p.gclid,utm_source:p.utm_source}));
  }
  if (a.ad_id !== '777' || c.source !== 'website' || c.ad_id !== '888') throw new Error('Control failed');
  if (b.source !== c.source) { console.log('FAIL stale Google cookie changes unknown-current-touch channel'); process.exitCode=1; }
})();`;
vm.runInNewContext(helpers + probe, {require,console,process,__dirname:path.resolve('_build/tests'),URL,URLSearchParams,setTimeout});
