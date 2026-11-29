// Codex round-1 repro (S1), copied from the challenge evidence and made asserting.
// Run from the site root: node _build/tests/reviewer_cookie_probe.js
const fs=require('fs'),vm=require('vm');
let helpers=fs.readFileSync('_build/tests/test_site_attribution.js','utf8').split('const results = [];')[0];
const suffix=`
(async()=>{
 let j=makeJar();
 let p=await submit('https://x.ca/lp-pools.html?utm_source=google&utm_medium=cpc&ad_id=777',j);
 console.log('POSITIVE_CONTROL',JSON.stringify({source:p.source,ad_id:p.ad_id}));
 j=makeJar();
 p=await submit('https://x.ca/lp-pools.html?ad_id=888',j);
 console.log('AD_ID_ONLY',JSON.stringify({source:p.source,ad_id:p.ad_id}));
 if(p.ad_id!=='888'){console.log('FAIL ad_id-only lost');process.exitCode=1;}else{console.log('PASS ad_id-only kept');}
})();`;
vm.runInNewContext(helpers+suffix,{require,console,process,__dirname:require('path').resolve('_build/tests'),URL,URLSearchParams,setTimeout});
