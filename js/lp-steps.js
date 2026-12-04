/* One question per screen on the paid LPs (L1516, spec PART A0 + A0.1, 2026-12-04).
   Progressive enhancement only. The three <select>s (reason / timeframe / town) stay in
   the form as the ONLY source of truth: same names, same option values. A tap sets the
   select's value; after the last question this file clicks the existing #fcNext, so
   site.js still gates step 1, fires form_step_1 + FormStep1, reveals #step2 and builds
   the submit payload exactly as before. site.js is not edited. No JS = the old selects.
   Loaded after site.js (both defer) on lp-*.html only. */
(function(){
  var f=document.getElementById('lead');
  if(!f||!f.classList.contains('form-card')) return;
  var s1=document.getElementById('step1'), next=document.getElementById('fcNext'),
      back=document.getElementById('fcBack'), prog=f.querySelector('.fc-prog');
  if(!s1||!next||!prog) return;
  var qs=[];
  ['reason','timeframe','town'].forEach(function(n){
    var sel=s1.querySelector('select[name="'+n+'"]'); if(!sel) return;
    var q=sel.previousElementSibling;
    qs.push({n:n,sel:sel,q:(q&&q.classList.contains('fc-q'))?q:null});
  });
  if(qs.length!==3) return;

  var css='.fc-1q .fc-native{display:none!important}'+
    '.fc-scr{display:none}.fc-scr.on{display:block;animation:fcIn .22s ease}'+
    '.fc-count{font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--brand-2);margin:0 0 6px}'+
    '.fc-opts{display:flex;flex-direction:column;gap:8px;margin-top:8px}'+
    '.fc-opt{display:flex;align-items:center;gap:12px;width:100%;min-height:50px;padding:11px 14px;border:1.5px solid var(--line);border-radius:11px;background:rgba(255,255,255,.03);color:#fff;font:inherit;font-size:16px;font-weight:600;line-height:1.3;text-align:left;cursor:pointer;-webkit-tap-highlight-color:transparent}'+
    '.fc-opt:hover,.fc-opt:focus-visible{border-color:var(--brand)}'+
    '.fc-dot{flex:0 0 22px;width:22px;height:22px;border-radius:50%;border:2px solid var(--muted);box-sizing:border-box}'+
    '.fc-opt[aria-checked="true"]{border-color:var(--brand)}'+
    '.fc-opt[aria-checked="true"] .fc-dot{border-color:var(--brand);background:var(--brand);box-shadow:inset 0 0 0 4px var(--panel)}'+
    '.fc-skip{background:none;border:0;color:var(--muted);text-decoration:underline;font:inherit;font-size:14px;padding:8px 0 0;cursor:pointer}';
  var st=document.createElement('style'); st.textContent=css; document.head.appendChild(st);
  f.classList.add('fc-1q');

  /* progress: 3 questions + the contact step. Keep #pg1 / #pg2 (site.js toggles #pg2). */
  var pg2=document.getElementById('pg2');
  for(var k=0;k<2;k++){var pip=document.createElement('i'); prog.insertBefore(pip,pg2);}
  var pips=prog.querySelectorAll('i'), total=pips.length;
  var count=document.createElement('div'); count.className='fc-count';
  prog.parentNode.insertBefore(count,prog.nextSibling);

  var scrs=[], cur=0, busy=false; /* busy: one pending advance at a time (double-tap guard) */
  function paint(i){
    for(var p=0;p<total;p++) pips[p].classList.toggle('on',p<=i);
    count.textContent=(i+1)+' of '+total;
  }
  function show(i){
    cur=i; busy=false;
    scrs.forEach(function(s,j){s.classList.toggle('on',j===i);});
    paint(i);
    var fo=scrs[i]&&(scrs[i].querySelector('.fc-opt[aria-checked="true"]')||scrs[i].querySelector('.fc-opt'));
    if(fo&&document.activeElement&&f.contains(document.activeElement)){try{fo.focus({preventScroll:true});}catch(_){}}
  }
  qs.forEach(function(o,i){
    if(o.q) o.q.classList.add('fc-native');
    o.sel.classList.add('fc-native');
    var scr=document.createElement('div'); scr.className='fc-scr';
    if(i>0){
      var b=document.createElement('button'); b.type='button'; b.className='fc-back';
      b.innerHTML='&larr; Back'; b.addEventListener('click',function(){show(i-1);});
      scr.appendChild(b);
    }
    var h=document.createElement('div'); h.className='fc-q'; h.id='fcq-'+o.n;
    h.textContent=o.q?o.q.textContent:''; scr.appendChild(h);
    var list=document.createElement('div'); list.className='fc-opts';
    list.setAttribute('role','radiogroup'); list.setAttribute('aria-labelledby',h.id);
    Array.prototype.forEach.call(o.sel.options,function(opt){
      if(opt.disabled||opt.value==='') return;
      var r=document.createElement('button'); r.type='button'; r.className='fc-opt';
      r.setAttribute('role','radio'); r.setAttribute('aria-checked','false');
      var dot=document.createElement('span'); dot.className='fc-dot'; dot.setAttribute('aria-hidden','true');
      var t=document.createElement('span'); t.textContent=opt.text;
      r.appendChild(dot); r.appendChild(t);
      r.addEventListener('click',function(){
        if(busy) return; busy=true;
        o.sel.value=opt.value;
        try{o.sel.dispatchEvent(new Event('change',{bubbles:true}));}catch(_){}
        Array.prototype.forEach.call(list.children,function(x){x.setAttribute('aria-checked',x===r?'true':'false');});
        setTimeout(function(){
          if(i<qs.length-1){show(i+1);}
          else{next.click(); if(document.getElementById('step2').classList.contains('on')) paint(total-1); busy=false;}
        },180);
      });
      list.appendChild(r);
    });
    scr.appendChild(list);
    if(o.n==='timeframe'){ /* timeframe has been optional since 2026-08-21: keep a way past it */
      var sk=document.createElement('button'); sk.type='button'; sk.className='fc-skip';
      sk.textContent='Optional, continue';
      sk.addEventListener('click',function(){
        if(busy) return;
        o.sel.value='';
        Array.prototype.forEach.call(list.children,function(x){x.setAttribute('aria-checked','false');});
        show(i+1);
      });
      scr.appendChild(sk);
    }
    s1.insertBefore(scr,next);
    scrs.push(scr);
  });
  next.classList.add('fc-native');
  if(back) back.addEventListener('click',function(){show(qs.length-1);});
  show(0);
})();
