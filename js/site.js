// ---- ad-level attribution helpers (2026-11-29, shared by capture + submit) ----
// Every key the page keeps for "which ad brought this lead". All cookied as _<key>.
var CE_ATTR=['utm_source','utm_medium','utm_campaign','utm_content','utm_term','utm_id',
  'ad_id','adset_id','campaign_id','adgroup_id','keyword','matchtype','fbclid'];
// The click decides the channel, never the page path (lp- pages take Google AND
// Meta traffic; the old path rule labelled every Google click on them 'meta-lp').
function ceDeriveSource(a){
  a=a||{};
  var us=String(a.utm_source||'').toLowerCase(), um=String(a.utm_medium||'').toLowerCase();
  if(a.gclid||a.wbraid||a.gbraid) return 'google-ads';
  if(a.fbclid||['fb','facebook','ig','instagram','meta'].indexOf(us)>=0) return 'meta-ads';
  if(us==='googlebusinessprofile') return 'gbp';
  // iOS Link Tracking Protection strips gclid but leaves the utm suffix behind
  if(us==='google'&&['cpc','ppc','paid','paidsearch'].indexOf(um)>=0) return 'google-ads';
  if(us) return us;
  return 'website';
}
// Page slug: last path segment minus .html; root (and /index.html) -> 'index'.
function cePageSlug(pathname){
  var seg=String(pathname||'').split('/').filter(Boolean).pop()||'index';
  return seg.replace(/\.html$/,'')||'index';
}
function ceGetA(n){
  var v=('; '+document.cookie).split('; '+n+'=');
  if(v.length!==2) return '';
  v=v.pop().split(';').shift();
  try{return decodeURIComponent(v);}catch(_){return v;}   // pre-2026-11-29 cookies were raw
}
if(typeof module!=='undefined'&&module.exports){module.exports={ceDeriveSource:ceDeriveSource,cePageSlug:cePageSlug,CE_ATTR:CE_ATTR};}

// Record phone taps separately from accepted form leads.
// GA4-only: a tap does not prove a connected call. Preserve tel: navigation.
  (function(){
    document.addEventListener('click', function(e){
      var a = e.target && e.target.closest ? e.target.closest('a[href^="tel:"]') : null;
      if(!a) return;
      try{ gtag('event','phone_click',{send_to:'G-0YEVFG52V0'}); }catch(_){}
    }, true);
  })();

  // ---- click-id capture -> 90 day cookie -> hidden gclid on the form-card ----
  (function(){
    function setC(n,v){document.cookie=n+'='+v+';path=/;max-age='+(90*86400)+';SameSite=Lax';}
    function getC(n){var v=('; '+document.cookie).split('; '+n+'=');return v.length===2?v.pop().split(';').shift():'';}
    // empty value = expire the cookie, so a replaced touch leaves no stale keys behind
    function setA(n,v){document.cookie=n+'='+encodeURIComponent(v)+';path=/;max-age='+(v?90*86400:0)+';SameSite=Lax';}
    try{
      var p=new URLSearchParams(location.search);
      if(p.get('gclid'))setC('_gclid',p.get('gclid'));
      // wbraid / gbraid are what Google sends INSTEAD of gclid on privacy-restricted
      // (largely iOS) clicks. Without them those conversions cannot be matched back at
      // all. They are distinct fields in Google's import, NOT interchangeable with gclid,
      // so they are cookied and sent under their own names — never folded into _gclid.
      if(p.get('wbraid'))setC('_wbraid',p.get('wbraid'));
      if(p.get('gbraid'))setC('_gbraid',p.get('gbraid'));
      if(p.get('fbclid'))setC('_fbc','fb.1.'+Date.now()+'.'+p.get('fbclid'));
      // ---- ad-level attribution set (2026-11-29) ----
      // Cookied on landing so a visitor who converts on a later page (or a later
      // session, 90d) keeps the ad that brought them. The set is written as ONE
      // unit and only when this URL carries an attributed touch (a click id or
      // any utm_*): a later bare visit never clobbers it, a new paid click
      // replaces all of it (so a Meta click never inherits an old Google keyword).
      // Click-id cookies above are deliberately NOT cleared: Google/Meta still
      // need them to match their own conversions.
      // Values are URI-encoded: Meta campaign/ad names carry spaces and symbols.
      var touch=ceDeriveSource({gclid:p.get('gclid'),wbraid:p.get('wbraid'),gbraid:p.get('gbraid'),
        fbclid:p.get('fbclid'),utm_source:p.get('utm_source'),utm_medium:p.get('utm_medium')});
      // LAST-TOUCH: any attribution param counts as a touch, even alone. The
      // whole stored set INCLUDING the stored channel is dropped and rebuilt from
      // this URL only, so ?ad_id=888 after an earlier Google visit is 'website',
      // never an inherited google-ads (Codex round 2). Click-id cookies stay.
      var hasAttr=CE_ATTR.some(function(k){return p.get(k);});
      if(touch!=='website'||hasAttr){
        CE_ATTR.forEach(function(k){setA('_'+k,p.get(k)||'');});
        setA('_ce_src',touch);
      }
      var g=getC('_gclid'), f=document.querySelector('form.form-card');
      if(g&&f&&!f.querySelector('[name=gclid]')){var i=document.createElement('input');i.type='hidden';i.name='gclid';i.value=g;f.appendChild(i);}
    }catch(_){}
  })();

  // ---- two-step: gate step 1 on all three qualifiers, then reveal contact ----
  (function(){
    var f=document.getElementById('lead');
    // Pages without a form (About, Services, Blog, Design, Our Work, Commercial,
    // Privacy, Thank You) load this same file. Bail rather than throw.
    if(!f) return;
    function val(n){var el=f.querySelector('[name="'+n+'"]');return el?el.value:'';}
    document.getElementById('fcNext').addEventListener('click',function(){
      var err=document.getElementById('fcErr');
      /* timeframe NOT gated (2026-08-21). The HTML `required` attr is only half the
         lock — this line blocked independently, so unrequiring the field alone would
         have shipped nothing. Same defect fixed on another build 2026-08-20. */
      if(!val('reason')||!val('town')){err.classList.add('on');return;}
      err.classList.remove('on');
      document.getElementById('step1').classList.remove('on');
      document.getElementById('step2').classList.add('on');
      document.getElementById('pg2').classList.add('on');
      f.scrollIntoView({behavior:'smooth',block:'center'});
      // step1 -> step2 drop-off measurement (non-optional per the build spec)
      try{gtag('event','form_step_1',{reason:val('reason'),timeframe:val('timeframe'),town:val('town')});}catch(_){}
      try{fbq('trackCustom','FormStep1');}catch(_){}
      setTimeout(function(){var n=document.getElementById('name');n&&n.focus();},260);
    });
    document.getElementById('fcBack').addEventListener('click',function(){
      document.getElementById('step2').classList.remove('on');
      document.getElementById('step1').classList.add('on');
      document.getElementById('pg2').classList.remove('on');
      f.scrollIntoView({behavior:'smooth',block:'center'});
    });
  })();

  var leadForm=document.getElementById('lead');
  if(leadForm) leadForm.addEventListener('submit',async function(e){
    e.preventDefault();
    if(this.dataset.submitting==='true') return;
    if(this.company && this.company.value){return;}                  // honeypot -> drop bots
    function val(n){var el=this.querySelector('[name="'+n+'"]');return el?el.value:'';}
    val=val.bind(this);
    var reason=val('reason'), timeframe=val('timeframe'), town=val('town');
    /* EMAIL IS BACK IN THE GATE, 2026-08-23, John's call, at Brad's request.
       Reversing the 2026-08-21 cut. Reasoning is QUALITY, not volume: Brad answers these
       himself and vets by email, and someone who will not leave an address is the lead
       the Sep 3 read is meant to filter out (L0225 judges that read on quality). Bonus:
       email is the strongest Enhanced Conversions key, so match rates improve too.
       ⛔ This makes CE's form change TWICE inside one measurement window (Aug 21 cut,
       Aug 23 restore) — the Sep 3 per-LP read needs BOTH dates as breakpoints (L0195).
       timeframe stays optional. */
    /* ADDRESS required 2026-09-06, Brad's ask (L1154): street address so he can look at the property before he calls. */
    if(!this.name.value||!this.phone.value||!this.email.value||!this.address.value||!reason||!town){
      this.reportValidity&&this.reportValidity();return;}
    function getC(n){var v=('; '+document.cookie).split('; '+n+'=');return v.length===2?v.pop().split(';').shift():'';}
    var eid='ce-'+Date.now()+'-'+Math.floor(Math.random()*1e6);       // shared id: browser + server dedupe
    // Channel: the touch cookied on landing wins, 'website' included; only a
    // visitor cookied before 2026-11-29 (no _ce_src at all) is derived from the
    // click ids they still hold.
    var src=ceGetA('_ce_src')||ceDeriveSource({gclid:getC('_gclid'),wbraid:getC('_wbraid'),
      gbraid:getC('_gbraid'),fbclid:ceGetA('_fbclid')||getC('_fbc'),
      utm_source:ceGetA('_utm_source'),utm_medium:ceGetA('_utm_medium')});
    var payload={name:this.name.value,phone:this.phone.value,email:this.email.value,
      address:this.address.value.trim(),town:town,reason:reason,timeframe:timeframe,
      page:cePageSlug(location.pathname),
      gclid:getC('_gclid'),wbraid:getC('_wbraid'),gbraid:getC('_gbraid'),
      fbp:getC('_fbp'),fbc:getC('_fbc'),event_id:eid,source:src,
      utm_source:ceGetA('_utm_source'),utm_medium:ceGetA('_utm_medium'),utm_campaign:ceGetA('_utm_campaign'),
      utm_content:ceGetA('_utm_content'),utm_term:ceGetA('_utm_term'),utm_id:ceGetA('_utm_id'),
      ad_id:ceGetA('_ad_id'),adset_id:ceGetA('_adset_id'),campaign_id:ceGetA('_campaign_id'),
      adgroup_id:ceGetA('_adgroup_id'),keyword:ceGetA('_keyword'),matchtype:ceGetA('_matchtype'),
      fbclid:ceGetA('_fbclid')};
    // Confirm lead acceptance before showing success or counting a conversion.
    var form=this, submitButton=this.querySelector('[type="submit"]');
    var error=this.querySelector('.fc-submit-error');
    if(!error){
      error=document.createElement('div');
      error.className='fc-err fc-submit-error';
      error.setAttribute('role','alert');
      submitButton.insertAdjacentElement('afterend',error);
    }
    error.classList.remove('on');
    this.dataset.submitting='true';
    submitButton.disabled=true;
    try{
      var response=await fetch('https://profound-truth-production-4190.up.railway.app/webhook/creative_edge/lp-lead',
        {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload),keepalive:true});
      var result=await response.json();
      if(!response.ok || result.status!=='ok' || !result.contact_id){
        throw new Error(result.error==='invalid_phone'?'invalid_phone':'not_accepted');
      }
    }catch(err){
      error.textContent=err.message==='invalid_phone'
        ? 'Please check your phone number and try again.'
        : "We couldn't send your enquiry. Please try again, or call (250) 812 6112.";
      error.classList.add('on');
      return;
    }finally{
      form.dataset.submitting='false';
      submitButton.disabled=false;
    }
    // (1) browser signal — Google live (conv action 7704636228).
    // Meta browser-side stays PageView-only BY DESIGN: `Lead` fires server-side via
    // Railway CAPI on qualified submits (event_id above is the dedupe key if that
    // ever changes). Do not add fbq('track','Lead') here.
    // Enhanced Conversions: hand gtag the raw values BEFORE the conversion event —
    // Google hashes them client-side. Email is the strongest key; phone + name/city back it up.
    try{
      var nm=this.name.value.trim(), sp=nm.indexOf(' ');
      // Match the handler's accepted Canadian/NANP phone format (E.164).
      var phoneDigits=this.phone.value.replace(/\D/g,'');
      var ecPhone=phoneDigits.length===10?'+1'+phoneDigits:
        (phoneDigits.length===11&&phoneDigits.charAt(0)==='1'?'+'+phoneDigits:'');
      gtag('set','user_data',{
        email:this.email.value.trim().toLowerCase(),
        phone_number:ecPhone,
        address:{first_name:(sp>0?nm.slice(0,sp):nm),last_name:(sp>0?nm.slice(sp+1):''),
                 street:this.address.value.trim(),city:town,country:'CA'}
      });
    }catch(_){}
    try{gtag('event','conversion',{send_to:'AW-18360839838/TmuOCMTW7dkcEJ7dkLNE',transaction_id:eid});}catch(_){}
    /* GA4 generate_lead. Added 2026-08-20 — it was missing, so Google ADS could see
       leads and GA4 could not, and the funnel had no terminal event. That makes
       "zero leads" and "we cannot see leads" produce identical output, which is
       exactly how a zero-lead week on an earlier build went undiagnosed.
       send_to is PINNED to the GA4 id deliberately: an unpinned gtag('event') fans
       out to every configured target including the AW- above, which would
       double-count the Ads conversion fired on the previous line. */
    try{gtag('event','generate_lead',{send_to:'G-0YEVFG52V0',event_id:eid,
      page:(location.pathname.split('/').pop()||'index').replace(/\.html$/,''),
      value:0,currency:'CAD'});}catch(_){}
    // (3) thank you
    this.style.display='none';
    // #done lives next to the form. Guard it: a page that ships a form without
    // a success block would otherwise hide the form and tell the person nothing.
    var d=document.getElementById('done');
    if(d){d.classList.add('on'); d.scrollIntoView({behavior:'smooth',block:'center'});}
    else{location.href='thank-you.html';}
  });

/* A0.1 (2026-09-12): on phones the hero CTA opens the form-card as a full-screen overlay; desktop scrolls to it.
   No DOM move - the two-step logic, honeypot, gclid cookie and submit handler above are untouched. */
function a01OpenForm(e){
  if(e){e.preventDefault();e.stopPropagation();}
  var f=document.querySelector('form.form-card');
  if(window.innerWidth>860){ if(f){ try{f.scrollIntoView({behavior:'smooth',block:'center'});}catch(_){} } return false; }
  document.documentElement.classList.add('a01-open');
  var col=document.querySelector('.h-form'); if(col) col.scrollTop=0;
  try{ if(typeof gtag!=='undefined') gtag('event','a01_form_open'); }catch(_){}
  return false;
}
function a01CloseForm(){ document.documentElement.classList.remove('a01-open'); }
document.addEventListener('click',function(ev){
  var a=ev.target&&ev.target.closest?ev.target.closest('a[href="#lead"]'):null;
  if(a&&a.id!=='a01Cta'&&window.innerWidth<=860&&document.querySelector('.a01-media')){ a01OpenForm(ev); }
},true);
document.addEventListener('keydown',function(ev){ if(ev.key==='Escape') a01CloseForm(); });

