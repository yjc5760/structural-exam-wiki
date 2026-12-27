/* 由 scripts/add_material_links.py 產生，勿直接改；正本是 scripts/lecture_store.js、scripts/redo_pick.js、scripts/lecture_app.js */
/* 講義進度的唯一讀寫處：併入各科 study/assets/lecture.js（add_material_links.py），也嵌進起點頁（build_start.py）；勿在別處另寫一份。
   localStorage「ew_lec_v1」＝{v:1, u:{單元:{s,p,t}}, q:{單元:{自測代碼:{g,t}}}, x:{題號:{g,t}}}
   u 上次讀到：s 節 id、p 全頁百分比；q 自我檢測：g 1 卡住 2 講得出來；x 精選題：g 1 卡關 2 寫對；t 最後更新（分）。
   精選題以題號記，同一題出現在兩份講義時共用。閃卡進度另存 ew_fc_v2（flashcards_store.js），兩者互不讀寫。
   錯題重寫（2026-12-27 起）：寫錯過的題多記 r 原因（WHY 的索引，0 沒選）、b 重寫寫對次數、d 下次重寫日（1970 起的本地日數，0 不再排）、w 寫錯次數。
   寫錯 → IV[0] 天後重寫 → 到期寫對 → IV[1] 天後再確認一次 → 到期又寫對就不再排；任何一次又寫錯就從頭排。
   沒到期就按寫對：狀態照改，但仍會在原定日期排回來（剛看過解答寫對的不算）。沒有這四欄的舊「卡關」紀錄，讀取時由打卡日推算。 */
var LC=(function(){
var K='ew_lec_v1',B=36,IV=[3,14],WHY=['沒選原因','觀念不懂','公式忘了','計算錯誤','時間不夠','看錯題意'];
function now(){return Math.floor(Date.now()/6e4)}
/* 分 → 本地日數；不給就是今天 */
function day(m){var d=m===undefined?new Date():new Date(m*6e4);return Math.floor((d.getTime()-d.getTimezoneOffset()*6e4)/864e5)}
function load(){var o=null;try{o=JSON.parse(localStorage.getItem(K))}catch(e){}
  if(!o||typeof o!=='object')o={};o.v=1;['u','q','x'].forEach(function(k){if(!o[k]||typeof o[k]!=='object')o[k]={}});return o}
function put(o){try{localStorage.setItem(K,JSON.stringify(o));return true}catch(e){return false}}
function set(m,k,g){if(g)m[k]={g:g,t:now()};else delete m[k]}
function pos(u,s,p){var o=load();if(s===undefined)return o.u[u]||null;o.u[u]={s:s,p:p,t:now()};put(o)}
function q(u,k,g){var o=load(),m=o.q[u]||(o.q[u]={});if(g===undefined)return m[k]?m[k].g:0;set(m,k,g);put(o)}
/* 補上舊「卡關」紀錄缺的重寫欄位（只在讀取時算，不寫回） */
function full(r){return r&&r.g===1&&!r.w?{g:1,t:r.t,r:0,b:0,d:day(r.t||0)+IV[0],w:1}:r}
/* x(題號) 讀狀態；x(題號,0) 清除、x(題號,1,原因) 寫錯、x(題號,2) 寫對 */
function x(id,g,why){
  var o=load(),r=full(o.x[id]),t=day();if(g===undefined)return r?r.g:0;
  if(!g)delete o.x[id];
  else if(g===1){
    if(r&&r.g===1&&day(r.t)===t&&r.d>t)r={g:1,t:now(),r:why||0,b:0,d:r.d,w:r.w};   /* 同一天改原因，不多算一次 */
    else r={g:1,t:now(),r:why||0,b:0,d:t+IV[0],w:(r&&r.w||0)+1};
    o.x[id]=r}
  else if(!r||!r.w)o.x[id]={g:2,t:now()};
  else{if(r.d&&r.d<=t){r.b++;r.d=r.b<IV.length?t+IV[r.b]:0}r.g=2;r.t=now();o.x[id]=r}
  put(o)}
/* 一題的重寫排程；沒寫錯過回 null。left 還有幾天（≤0 到期），d 為 0 表示已排完 */
function plan(id){var r=full(load().x[id]);return r&&r.w?{id:id,g:r.g,r:r.r||0,b:r.b||0,d:r.d||0,w:r.w,t:r.t,left:r.d?r.d-day():null}:null}
/* 所有還在排程中的題，先到期的在前；給科目代碼就只回該科。日後排每日任務也讀這裡 */
function redo(subj){return Object.keys(load().x).filter(function(i){return !subj||i.slice(0,3)===subj+'-'}).map(plan)
  .filter(function(p){return p&&p.d}).sort(function(a,b){return a.d-b.d||b.w-a.w||(a.id<b.id?-1:1)})}
/* 復原用：raw(題號) 取出原紀錄，raw(題號,原紀錄) 放回 */
function raw(id,r){var o=load();if(arguments.length<2)return o.x[id]||null;if(r)o.x[id]=r;else delete o.x[id];put(o)}
/* 單元小計。keys 自測代碼、ids 精選題號 */
function stat(u,keys,ids){var o=load(),m=o.q[u]||{},r={pos:o.u[u]||null,qn:keys.length,qok:0,qbad:0,xn:ids.length,xok:0,xbad:0};
  keys.forEach(function(k){if(m[k]){if(m[k].g===2)r.qok++;else r.qbad++}});
  ids.forEach(function(i){if(o.x[i]){if(o.x[i].g===2)r.xok++;else r.xbad++}});return r}
function clear(u,ids){var o=load();delete o.u[u];delete o.q[u];ids.forEach(function(i){delete o.x[i]});put(o)}
/* 進度碼：EWLC1|u.單元.節.百分比.時間|q.單元.代碼.g.t|x.題號.g.t|…|總筆數（數字 36 進位）。五科一起匯出；寫錯過的題是 x.題號.g.t.r.b.d.w */
function dump(){var o=load(),a=[],n36=function(v){return (v||0).toString(B)};
  Object.keys(o.u).sort().forEach(function(u){var r=o.u[u];a.push(['u',u,r.s,n36(r.p),n36(r.t)].join('.'))});
  Object.keys(o.q).sort().forEach(function(u){Object.keys(o.q[u]).forEach(function(k){var r=o.q[u][k];a.push(['q',u,k,n36(r.g),n36(r.t)].join('.'))})});
  Object.keys(o.x).sort().forEach(function(i){var r=o.x[i];a.push(['x',i,n36(r.g),n36(r.t)].concat(r.w?[n36(r.r),n36(r.b),n36(r.d),n36(r.w)]:[]).join('.'))});
  return {code:['EWLC1'].concat(a,n36(a.length)).join('|'),n:a.length}}
/* 匯入是合併：同一項留時間較新的；格式或筆數不對就整份不收 */
function restore(s){
  var p=String(s).replace(/\s+/g,'').split('|'),bad={err:'進度碼不完整或被改過，沒有匯入'},got=[];
  if(p[0]==='EWFC2')return {err:'這是閃卡的進度碼，請到閃卡頁匯入'};
  if(p.length<2||p[0]!=='EWLC1')return {err:'這不是講義進度碼（開頭應為 EWLC1）'};
  for(var i=1;i<p.length-1;i++){
    var m=/^u\.([A-Z]{2}-U\d+-\d+)\.(s\d+[a-z]?)\.([0-9a-z]{1,2})\.([0-9a-z]{1,8})$/.exec(p[i]);
    if(m){got.push(['u',m[1],{s:m[2],p:Math.min(100,parseInt(m[3],B)),t:parseInt(m[4],B)}]);continue}
    m=/^q\.([A-Z]{2}-U\d+-\d+)\.([0-9a-f]{4,16})\.([12])\.([0-9a-z]{1,8})$/.exec(p[i]);
    if(m){got.push(['q',m[2],{g:+m[3],t:parseInt(m[4],B)},m[1]]);continue}
    m=/^x\.([A-Z]{2}-\d{4}-\d+)\.([12])\.([0-9a-z]{1,8})(?:\.([0-5])\.([0-2])\.([0-9a-z]{1,8})\.([0-9a-z]{1,3}))?$/.exec(p[i]);
    if(!m)return bad;
    var r={g:+m[2],t:parseInt(m[3],B)};
    if(m[7]&&parseInt(m[7],B)){r.r=+m[4];r.b=+m[5];r.d=Math.min(parseInt(m[6],B),day()+IV[1]);r.w=parseInt(m[7],B)}
    got.push(['x',m[1],r]);
  }
  if(got.length!==parseInt(p[p.length-1],B))return {err:'進度碼少了一截，沒有匯入'};
  var o=load(),ch=0;
  got.forEach(function(r){var d=r[0]==='q'?(o.q[r[3]]||(o.q[r[3]]={})):o[r[0]];if(!d[r[1]]||r[2].t>d[r[1]].t){d[r[1]]=r[2];ch++}});
  if(!put(o))return {err:'瀏覽器不讓本頁存資料，沒有匯入'};
  return {n:got.length,ch:ch};
}
return {WHY:WHY,day:day,plan:plan,redo:redo,raw:raw,pos:pos,q:q,x:x,stat:stat,clear:clear,dump:dump,restore:restore};
})();
/* 考題打卡選單的唯一正本（2026-12-27）：講義、單元總覽、出題頻率熱圖、起點頁都用這一份；要接在 lecture_store.js（LC）後面。
   RP.open(按鈕, 題號, 完成後呼叫) 開選單：寫對，或寫錯並選原因；RP.label(題號, [未寫, 卡關, 寫對]) 回傳按鈕文字（含下次重寫日）。
   用選單而不是「點一下換下一個狀態」：循環切換時，要標寫對得先經過卡關，會誤排進重寫清單。 */
var RP=(function(){
var box=null,from=null;
function date(d){var x=new Date(d*864e5);return (x.getUTCMonth()+1)+'/'+x.getUTCDate()}
function label(id,T){var g=LC.x(id),p=LC.plan(id);if(!p||!p.d)return T[g];
  if(p.left<=0)return '🔁 今天該重寫';
  return g===1?'⚠️ '+(p.r?LC.WHY[p.r]:T[1].replace(/^\S+\s*/,''))+'・'+date(p.d)+' 重寫':T[2]+'・'+date(p.d)+' 再寫'}
function css(){if(document.getElementById('rp-css'))return;var s=document.createElement('style');s.id='rp-css';
  s.textContent='.rp{position:absolute;z-index:9999;width:270px;max-width:calc(100vw - 16px);box-sizing:border-box;background:#fff;color:#263238;border:1px solid #b0bec5;border-radius:10px;box-shadow:0 6px 24px rgba(0,0,0,.22);padding:12px;font:14px/1.6 "Noto Sans TC","Microsoft JhengHei",system-ui,sans-serif;text-align:left}'
  +'.rp p{margin:0 0 6px;font-size:13px;color:#455a64}.rp p.h{font-weight:700;font-size:14px;color:#263238}.rp div{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px}'
  +'.rp button{font:600 13px/1.5 inherit;font-family:inherit;cursor:pointer;border:1px solid #cfd8dc;background:#f5f7f8;color:#37474f;border-radius:8px;padding:6px 10px;margin:0}.rp button:hover{background:#e3e9ec}'
  +'.rp button.ok{flex:1;background:#e8f5e9;border-color:#a5d6a7;color:#1b5e20}.rp button.no{background:#fff3e0;border-color:#ffb74d;color:#8a3000}.rp button[aria-pressed=true]{outline:2px solid #1565c0}'
  +'.rp button.cl{background:none;border:0;padding:0;color:#546e7a;text-decoration:underline}.rp :focus-visible{outline:3px solid #ffb300;outline-offset:1px}@media print{.rp{display:none!important}}';
  document.head.appendChild(s)}
function shut(back){if(!box)return;box.remove();box=null;var f=from;from=null;if(back&&f&&f.isConnected)f.focus()}
function open(btn,id,done){
  var again=from===btn;shut();if(again)return;css();from=btn;
  var g=LC.x(id),p=LC.plan(id);box=document.createElement('div');box.className='rp';box.setAttribute('role','dialog');box.setAttribute('aria-label',id+' 打卡');
  function add(tag,cls,t,par,fn){var e=document.createElement(tag);if(cls)e.className=cls;e.textContent=t;if(fn){e.type='button';e.onclick=fn}(par||box).appendChild(e);return e}
  function pick(g,why){return function(){LC.x(id,g,why);shut(true);done&&done()}}
  add('p','h',id+' 寫得怎樣？');
  if(p)add('p','','寫錯過 '+p.w+' 次'+(p.d?p.left<=0?'，今天該重寫':'，'+date(p.d)+' 排回來重寫':'，重寫都過關了'));
  add('button','ok','✅ 自己寫對',add('div','',''),pick(2)).setAttribute('aria-pressed',g===2);
  add('p','','寫錯或寫不完，主要卡在哪裡？');
  var d=add('div','','');
  LC.WHY.forEach(function(w,i){if(i)add('button','no',w,d,pick(1,i)).setAttribute('aria-pressed',g===1&&p.r===i)});
  if(g)add('button','cl','清除這題的紀錄',null,pick(0));
  document.body.appendChild(box);
  /* absolute 的基準是 body 或整頁，量一次差多少再擺 */
  var b=btn.getBoundingClientRect();box.style.left='0px';box.style.top='0px';var o=box.getBoundingClientRect(),w=document.documentElement.clientWidth;
  var y=b.bottom+6;if(y+o.height>innerHeight&&b.top-6-o.height>0)y=b.top-6-o.height;
  box.style.left=(Math.max(8,Math.min(b.left,w-o.width-8))-o.left)+'px';box.style.top=(y-o.top)+'px';
  box.querySelector('button').focus({preventScroll:true});
}
document.addEventListener('keydown',function(e){if(box&&e.key==='Escape'){e.stopPropagation();shut(true)}},true);
document.addEventListener('click',function(e){if(box&&!box.contains(e.target)&&!(from&&from.contains(e.target)))shut()},true);
return {open:open,label:label,date:date};
})();
/* 觀念講義的閱讀功能（五科 37 份共用；正本在 scripts/，由 add_material_links.py 併上 lecture_store.js 後放到各科 study/assets/lecture.js）。
   只在螢幕上作用：列印（含 print_pdf.py）時整支不執行，PDF 與沒有本檔時相同。講義本文一律不改寫，全部在載入後加上。 */
(function(){
if(matchMedia('print').matches)return;
document.documentElement.classList.add('lx-on');
document.addEventListener('DOMContentLoaded',function(){
var D={};try{D=JSON.parse(document.getElementById('lec-data').textContent)}catch(e){return}
var $=function(s,r){return (r||document).querySelector(s)},A=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var root=document.documentElement,main=$('main'),nav=$('nav'),UI={};
if(!main||!nav)return;
try{UI=JSON.parse(localStorage.getItem('ew_lec_ui'))||{}}catch(e){}
function saveUI(){try{localStorage.setItem('ew_lec_ui',JSON.stringify(UI))}catch(e){}}
function el(tag,cls,html,attrs){var e=document.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;
  for(var k in attrs||{})e.setAttribute(k,attrs[k]);return e}
function btn(cls,html,fn,title){var b=el('button',cls,html,{type:'button'});if(title)b.title=title;b.addEventListener('click',fn);return b}
var secs=A('section[id]',main),links={};
A('a[href^="#"]',nav).forEach(function(a){links[a.getAttribute('href').slice(1)]=a.textContent.trim()});
function h2(s){var h=$('h2',s);return h?h.textContent.trim():''}
function isSec(s,re){return re.test(h2(s))}
function label(s){return links[s.id]||h2(s).slice(0,14)}
function num(s){var m=/^s(\d+)(b?)$/.exec(s.id);return m?m[1]+(m[2]?'.5':''):''}

/* ---------- 節號定位與 §x.y 連結 ---------- */
var at={};
secs.forEach(function(s){var n=num(s);if(n)at[n]=s.id;
  A('h3,h4',s).forEach(function(h){var m=/^[§\s]*(\d+(?:\.\d+)+)(?![\d%])/.exec(h.textContent);
    if(m&&m[1].split('.')[0]===n.split('.')[0]&&!at[m[1]]){if(!h.id)h.id='s'+m[1].replace(/\./g,'-');at[m[1]]=h.id}})});
var REF=/§\s?(\d+(?:\.\d+)*)/g,
  CODE=/(?:(?:規範|ACI|AISC|ASCE|AASHTO|CNS|解說|年版|401-\d+|容許應力|教科書|條文)[^。；，,;：:（）()]{0,8}|(?:題解|解析|正本|該題)[^。；，,;：:（）()]{0,14}|[A-Z]{2}-\d{4}-\d+\s*)$/,AFTER=/^\s*(?:註明|附舊式)|^[a-z]|^-\d|^ ?PNA/,
  OTHER=/((?:[A-Z]{2}-)?U\d+-\d+)\s*(?:觀念)?(?:講義)?(?:的)?\s*$/,CHAIN=/^[\s、,，–—~～\-和與及\d.]*$/,
  BLOCK='td,th,p,li,summary,h3,h4,.cap,.lead,.trap,.why,.box,.tens,.comp,.chain,div,section';
function linkRefs(){
  var w=document.createTreeWalker(main,4,{acceptNode:function(n){
    var p=n.parentNode;return p.closest('svg,h2,button,script,style,.katex-html')?2:1}}),n,list=[],blk=null,txt='';
  while(n=w.nextNode()){var b=n.parentNode.closest(BLOCK);if(b!==blk){blk=b;txt=''}
    list.push([n,txt]);txt=(txt+n.data).slice(-60)}
  var last=null;
  list.forEach(function(it){
    var n=it[0],t=n.data,m,out=[],i=0;if(n.parentNode.closest('a,code,.katex'))return;REF.lastIndex=0;if(it[1]==='')last=null;
    while(m=REF.exec(t)){
      var pre=(it[1]+t.slice(0,m.index)).slice(-40),gap=last&&(last.n===n?t.slice(last.end,m.index):null),r;
      if(gap!==null&&last&&CHAIN.test(gap))r=last.r;
      else{var o=OTHER.exec(pre);r=o?(o[1].length>5?o[1]:D.s+'-'+o[1]):CODE.test(pre)?'code':''}
      last={n:n,end:m.index+m[0].length,r:r};
      var href=r==='code'||AFTER.test(t.slice(last.end))?'':r&&r!==D.u?(D.l.indexOf(r)>=0?'lecture-'+r+'.html#s'+m[1].replace(/\./g,'-'):''):at[m[1]]?'#'+at[m[1]]:'';
      if(!href)continue;
      out.push(t.slice(i,m.index));var a=el('a','sx');a.href=href;a.textContent=m[0];if(r&&r!==D.u)a.target='_blank';out.push(a);i=last.end;
    }
    if(!out.length)return;out.push(t.slice(i));
    var f=document.createDocumentFragment();out.forEach(function(x){f.appendChild(typeof x==='string'?document.createTextNode(x):x)});
    n.parentNode.replaceChild(f,n);
  });
}
linkRefs();

/* ---------- 急救版：留下主張、流程圖、陷阱、因果鏈、自我檢測 ---------- */
var CH=/因果鏈/,STAR=/精選|★|練題順序/,TBL=/對照|對應表|考點對應/,keep=[];
function isHead(e){return /^H[2-4]$/.test(e.tagName)}
secs.forEach(function(s,i){
  var k=[];
  if(isSec(s,/陷阱總表|自我檢測/)||(isSec(s,/因果鏈/)&&!STAR.test(h2(s))&&!isSec(s,/流程/)))k=[].slice.call(s.children);
  else{
    k=A('.trap,.chain',s);
    k=k.concat(A('.lead',s).slice(0,i?1:9));
    if(isSec(s,/流程/))k=k.concat(A('.fig,h3,h4',s));
    A('.box,.why',s).forEach(function(b){if(CH.test(b.textContent.trim().slice(0,30)))k.push(b)});
    A('h3,h4',s).forEach(function(h){if(!CH.test(h.textContent))return;
      for(var e=h;e&&(e===h||!isHead(e));e=e.nextElementSibling)k.push(e)});
    if(isSec(s,TBL)||(isSec(s,STAR)&&!isSec(s,CH)))k=[];
    else if(isSec(s,STAR))k=k.filter(function(e){return !e.closest('table')&&!(e.matches('.lead,.trap'))});
    if(k.length&&$('h2',s))k.push($('h2',s));
  }
  keep=keep.concat(k);
});
(function mark(e){[].forEach.call(e.children,function(c){
  if(keep.indexOf(c)>=0)return;
  if(keep.some(function(k){return c.contains(k)}))mark(c);else c.classList.add('kx-off')})})(main);
function textLen(e){return e.textContent.length}
function quick(on,stay){
  var cur=stay?null:current();
  root.classList.toggle('kx',on);
  bQuick.setAttribute('aria-pressed',on);bQuick.innerHTML=on?'📖 回完整版':'⚡ 急救版';
  strip.hidden=!on;measure();
  if(cur&&on&&cur.offsetParent===null)cur=secs[0];
  if(cur)cur.scrollIntoView();
  tick();
}
var strip=el('div','lx kx-strip','⚡ <b>考前急救版</b>：只留每節主張、解題流程圖、陷阱、因果鏈和自我檢測。',{role:'status'});strip.hidden=true;
strip.appendChild(btn('','回完整版',function(){quick(false)}));
main.insertBefore(strip,main.firstChild);

/* ---------- 範例遮罩：題目條件留著，其餘一步一步點開 ---------- */
var EX=/^[\s①-⑩]*(?:(?:完整)?手算|示範|範例|例題|算例|對照組手算)|^[\s①-⑩]*[A-Z]{2}-\d{4}-\d+(?!\s*(?:[、與]|的(?!斷面)))|手算|實算）/,GIVEN=/^[\s]*(?:題設|題目條件|條件|給定|已知|題目)[：:\s]/,masked=false,built=false;
function buildMask(){
  built=true;var units=[],seen=[],fresh=false;
  /* 範例標題後的第一段若沒有推導（箭頭、獨立算式）就是題目敘述，不遮 */
  function stmt(t,e){var f=fresh;fresh=false;return f&&!/\\Rightarrow|\\to\b|\\approx|⇒|→|∴|Step|步驟/.test(t)&&!(e&&e.querySelector('.katex-display'))}
  function cand(e){
    if(e.closest('.lx')||seen.indexOf(e)>=0)return;seen.push(e);
    if(e.matches('ul,ol'))[].forEach.call(e.children,cand);
    else if(e.matches('.box,.grid2,.grid2>div'))inBox(e,true);
    else if(!isHead(e)&&!e.matches('.fig')&&e.textContent.trim()&&!GIVEN.test(e.textContent)&&!stmt(e.textContent,e))units.push(e);
    else if(e.matches('.fig'))units.push(e);
  }
  function inBox(b,cont){ /* 盒內逐段；沒有包標籤的文字以換行為界包成一段。盒子第一段是標題，留著 */
    var run=[],first=true;
    function flush(){
      var t=run.map(function(x){return x.textContent}).join('').trim();
      if(t){if(first&&!cont)fresh=t.length<70;else if(t.length>1&&!GIVEN.test(t)&&!stmt(t)){var s=document.createElement('span');run[0].parentNode.insertBefore(s,run[0]);run.forEach(function(x){s.appendChild(x)});units.push(s)}first=false}
      run=[];
    }
    [].slice.call(b.childNodes).forEach(function(n){
      if(n.nodeType===8)return;
      if(n.nodeType===3){run.push(n);return}
      if(n.tagName==='BR'){flush();return}
      if(getComputedStyle(n).display.indexOf('inline')===0&&!n.querySelector('.katex-display')){run.push(n);return}
      flush();
      if(isHead(n)){first=false;return}
      if(first&&!cont){first=false;if(!n.querySelector('.katex-display')&&n.textContent.length<160){fresh=n.textContent.length<70;return}}
      cand(n);
    });
    flush();
  }
  secs.forEach(function(s){
    if((STAR.test(h2(s))||TBL.test(h2(s))||isSec(s,/陷阱|自我檢測|流程/))&&!isSec(s,/手算/))return;
    if(/手算/.test(h2(s))){[].forEach.call(s.children,function(c){if(!isHead(c)&&!c.matches('.lead'))cand(c)});return}
    A('h3,h4',s).forEach(function(h){if(!EX.test(h.textContent.replace(/^[§\d.\s]+/,'')))return;
      fresh=true;
      for(var e=h.nextElementSibling;e&&!(isHead(e)&&e.tagName<=h.tagName);e=e.nextElementSibling)if(!isHead(e))cand(e)});
    A('.box',s).forEach(function(b){if(!seen.some(function(x){return b.contains(x)||x.contains(b)})&&EX.test(b.textContent.trim().slice(0,40)))
      {seen.push(b);fresh=false;inBox(b,false)}});
  });
  /* 第一個遮住的步驟之前的圖是題目圖，不遮 */
  units=units.filter(function(u,i){return !(u.matches('.fig')&&(!i||units[i-1].closest('section')!==u.closest('section')||!(u.previousElementSibling&&u.previousElementSibling.classList.contains('mk'))))||(u.classList.add('mk'),true)});
  units.forEach(function(u){u.classList.add('mk')});
  A('.mk .mk',main).forEach(function(u){u.classList.remove('mk')});
  function open(e){var u=e.target.closest&&e.target.closest('.mk');if(!masked||!u||u.classList.contains('up'))return;
    if(e.type==='keydown'&&e.key!=='Enter'&&e.key!==' ')return;
    e.preventDefault();e.stopPropagation();u.classList.add('up');u.removeAttribute('role');u.removeAttribute('tabindex');u.removeAttribute('aria-label')}
  main.addEventListener('click',open,true);main.addEventListener('keydown',open,true);
}
function mask(on){
  if(!built)buildMask();
  masked=on;root.classList.toggle('mask',on);bMask.setAttribute('aria-pressed',on);bMask.innerHTML=on?'👁 顯示範例':'🙈 遮住範例';
  var us=A('.mk',main);
  us.forEach(function(u){u.classList.remove('up');if(on){u.setAttribute('role','button');u.tabIndex=0;u.setAttribute('aria-label','被遮住的步驟，按一下顯示')}
    else{u.removeAttribute('role');u.removeAttribute('tabindex');u.removeAttribute('aria-label')}});
  toast(on?(us.length?'範例的算式已遮住（'+us.length+' 段）。先自己想第一步，再點一下看那一段':'本頁沒有可遮的手算範例'):'範例已全部顯示');
}

/* ---------- 自我檢測 ---------- */
var tests=A('details[data-k]',main),qSec=tests[0]&&tests[0].closest('section'),keys=tests.map(function(d){return d.getAttribute('data-k')}),only=false,qBar;
function drawTests(){
  if(!qSec)return;var s=LC.stat(D.u,keys,[]);
  tests.forEach(function(d){var g=LC.q(D.u,d.getAttribute('data-k'));d.setAttribute('data-g',g);
    A('.qg button',d).forEach(function(b){b.setAttribute('aria-pressed',+b.value===g)});
    d.classList.toggle('lx-hide',only&&g!==1&&!d.hasAttribute('data-now'))});
  $('.qs',qBar).textContent='講得出來 '+s.qok+'｜卡住 '+s.qbad+'｜共 '+s.qn+' 題';
  $('.qo',qBar).setAttribute('aria-pressed',only);$('.qo',qBar).textContent=only?'看全部題目':'只看卡住的（'+s.qbad+'）';
  $('.qo',qBar).disabled=!only&&!s.qbad;badge();
}
if(qSec){
  qBar=el('div','lx bar','<span class="qs"></span>');
  qBar.appendChild(btn('','全部展開',function(){tests.forEach(function(d){d.open=true})}));
  qBar.appendChild(btn('','全部收合',function(){tests.forEach(function(d){d.open=false})}));
  qBar.appendChild(btn('qo','',function(){only=!only;tests.forEach(function(d){d.removeAttribute('data-now');if(only)d.open=false});drawTests()}));
  tests[0].parentNode.insertBefore(qBar,tests[0]);
  tests.forEach(function(d){
    var r=el('div','lx qg','<span>不看答案講得出來嗎？</span>');
    [[2,'✅ 講得出來'],[1,'⚠️ 卡住']].forEach(function(x){var b=btn('',x[1],function(){
      var k=d.getAttribute('data-k');if(only)d.setAttribute('data-now','');LC.q(D.u,k,LC.q(D.u,k)===x[0]?0:x[0]);drawTests()});b.value=x[0];r.appendChild(b)});
    d.appendChild(r)});
}

/* ---------- 精選題打卡與計時 ---------- */
var ST=['⬜ 未寫','⚠️ 卡關待重練','✅ 獨立寫對'],stars=[],xBar;
function drawStars(){
  stars.forEach(function(x){var g=LC.x(x.id);x.b.textContent=RP.label(x.id,ST);x.b.setAttribute('data-g',g);x.b.setAttribute('aria-label',x.id+' 目前：'+x.b.textContent.replace(/^\S+\s*/,'')+'，按一下打卡')});
  if(xBar){var s=LC.stat(D.u,[],D.x);xBar.innerHTML='<b>打卡</b>　獨立寫對 '+s.xok+'／'+s.xn+(s.xbad?'｜卡關待重練 '+s.xbad:'')+'　<small>寫完點狀態打卡；寫錯的題選原因，3 天後排回來重寫（<a href="../start.html#redo">今天該重寫的題</a>）；⏱ 是一題 25 分鐘的考場計時</small>'}
  badge();
}
A('a.pdfbtn[href^="practice/"]',main).forEach(function(p){
  var m=/([A-Z]{2}-\d{4}-\d+)-practice/.exec(p.getAttribute('href'));if(!m||D.x.indexOf(m[1])<0)return;
  var w=el('span','lx xt'),last=p;while(last.nextElementSibling&&last.nextElementSibling.classList.contains('vidbtn'))last=last.nextElementSibling;
  var b=btn('xs','',function(){RP.open(b,m[1],drawStars)});w.appendChild(b);
  w.appendChild(btn('xc','⏱ 25 分',function(){timer(m[1],25)},'印好練習卷後按下，開始計時'));
  last.parentNode.insertBefore(w,last.nextSibling);stars.push({id:m[1],b:b,el:w});
});
if(stars.length){var xs=stars[0].el.closest('section');xBar=el('div','lx bar');
  var top=stars[0].el;while(top.parentNode!==xs)top=top.parentNode;xs.insertBefore(xBar,top)}
/* 計時器：結束時刻存 sessionStorage，重新整理不會歸零 */
var tm=null,tbox=el('div','lx tm','<b></b><span class="tt" role="timer"></span>'),ac=null;tbox.hidden=true;
tbox.appendChild(btn('','＋5 分',function(){if(tm){tm.end=Math.max(tm.end,Date.now())+3e5;tm.rang=0;keepT();showT()}}));
tbox.appendChild(btn('','結束',function(){var id=tm&&tm.id;tm=null;keepT();tbox.hidden=true;document.title=title;
  var x=stars.filter(function(s){return s.id===id})[0];if(x){go(x.el);toast('寫得怎樣？在這裡點狀態打卡')}}));
document.body.appendChild(tbox);
var title=document.title;
function keepT(){try{tm?sessionStorage.setItem('ew_lec_tm',JSON.stringify(tm)):sessionStorage.removeItem('ew_lec_tm')}catch(e){}}
function beep(){if(!ac)return;[0,.5,1].forEach(function(d){var o=ac.createOscillator(),g=ac.createGain();o.frequency.value=880;g.gain.value=.15;
  o.connect(g);g.connect(ac.destination);o.start(ac.currentTime+d);o.stop(ac.currentTime+d+.25)})}
function timer(id,min){if(tm&&tm.id!==id&&!tm.rang&&tm.end>Date.now()){toast(tm.id+' 還在計時，先按「結束」');return}
  try{ac=ac||new (window.AudioContext||window.webkitAudioContext)();ac.resume()}catch(e){}
  tm={id:id,end:Date.now()+min*6e4,rang:0};keepT();showT();toast('開始計時 '+min+' 分鐘，時間到會響三聲')}
function showT(){if(!tm)return;tbox.hidden=false;$('b',tbox).textContent=tm.id;
  var s=Math.round((tm.end-Date.now())/1000),o=s<0,a=Math.abs(s),t=(o?'超時 ':'')+Math.floor(a/60)+':'+('0'+a%60).slice(-2);
  $('.tt',tbox).textContent=t;tbox.classList.toggle('over',o);document.title=t+'｜'+tm.id;
  if(o&&!tm.rang){tm.rang=1;keepT();beep()}}
setInterval(showT,1000);
try{tm=JSON.parse(sessionStorage.getItem('ew_lec_tm'))}catch(e){}
showT();

/* ---------- 考點表篩選 ---------- */
(function(){
  var maxY=D.y,groups={};
  A('table',main).forEach(function(t){
    var s=t.closest('section');if(!s||!isSec(s,TBL))return;
    var rows=A('tbody tr',t).map(function(r){var m=null;A('td',r).slice(0,2).some(function(c){var a=$('a[href^="problems-view/"]',c);
      m=a?/([A-Z]{2}-(\d{4})-\d+)/.exec(a.getAttribute('href')):/([A-Z]{2}-(\d{4})-\d+)/.exec(c.textContent);return m});return m&&{r:r,id:m[1],y:+m[2]}});
    if(rows.filter(Boolean).length<1)return;
    (groups[s.id]=groups[s.id]||{s:s,t:t,rows:[]}).rows.push.apply(groups[s.id].rows,rows.filter(Boolean));
  });
  Object.keys(groups).forEach(function(k){
    var g=groups[k];if(g.rows.length<8)return;
    var F=[['全部',function(){return true}],['近 5 年（'+(maxY-4)+'–'+maxY+'）',function(r){return r.y>maxY-5}],['只看精選題',function(r){return D.x.indexOf(r.id)>=0}]];
    (D.mk||[]).forEach(function(m){F.push([m,function(r){return D.m[r.id]===m||D.m[r.id]==='混合'}])});
    F=F.filter(function(f,i){return !i||g.rows.some(f[1])});
    var bar=el('div','lx bar','<b>篩選</b>'),c=el('span','qs');
    F.forEach(function(f,i){bar.appendChild(btn('fl',f[0],function(){
      var n=0;g.rows.forEach(function(r){var ok=f[1](r);r.r.classList.toggle('lx-hide',!ok);n+=ok});c.textContent=n+'／'+g.rows.length+' 題';
      A('.fl',bar).forEach(function(b,j){b.setAttribute('aria-pressed',i===j)})}))});
    bar.appendChild(c);var x=g.t;while(x.parentNode!==g.s)x=x.parentNode;
    /* 表格前若緊接小標題，篩選列放在小標題之前 */
    if(x.previousElementSibling&&/^H[34]$/.test(x.previousElementSibling.tagName))x=x.previousElementSibling;
    g.s.insertBefore(bar,x);$('.fl',bar).click();
  });
})();

/* ---------- 點圖放大 ---------- */
var lb=el('div','lx lb','<div class="lbv"></div>',{role:'dialog','aria-modal':'true','aria-label':'圖片放大'}),lv=$('.lbv',lb),Z={s:1,x:0,y:0},P={},lbFrom=null,moved=0;lb.hidden=true;
function apply(){lv.firstChild.style.transform='translate('+Z.x+'px,'+Z.y+'px) scale('+Z.s+')'}
function zoom(f,cx,cy){var n=Math.min(12,Math.max(.5,Z.s*f));f=n/Z.s;var r=lv.getBoundingClientRect();if(cx==null){cx=r.width/2;cy=r.height/2}
  Z.x=cx-(cx-Z.x)*f;Z.y=cy-(cy-Z.y)*f;Z.s=n;apply()}
function fit(){var g=lv.firstChild,r=lv.getBoundingClientRect(),k=Math.min(r.width/g._w,r.height/g._h)*.97;
  g.style.width=g._w*k+'px';g.style.height=g._h*k+'px';Z={s:1,x:(r.width-g._w*k)/2,y:(r.height-g._h*k)/2};apply()}
function openFig(g,from){
  var c=g.cloneNode(true),vb=g.viewBox&&g.viewBox.baseVal,r=g.getBoundingClientRect();
  c._w=vb&&vb.width||g.naturalWidth||r.width;c._h=vb&&vb.height||g.naturalHeight||r.height;
  c.removeAttribute('style');c.removeAttribute('class');c.style.cssText='position:absolute;left:0;top:0;max-width:none;min-width:0;transform-origin:0 0';
  lv.innerHTML='';lv.appendChild(c);lb.hidden=false;root.classList.add('lb-on');lbFrom=from;P={};fit();$('.lbx',lb).focus();
}
function closeFig(){lb.hidden=true;root.classList.remove('lb-on');lv.innerHTML='';if(lbFrom)lbFrom.focus({preventScroll:true})}
var lbb=el('div','lbb');
lbb.appendChild(btn('','－',function(){zoom(1/1.4)},'縮小'));lbb.appendChild(btn('','＋',function(){zoom(1.4)},'放大'));
lbb.appendChild(btn('','符合畫面',fit));lbb.appendChild(btn('lbx','✕ 關閉',closeFig));lb.appendChild(lbb);document.body.appendChild(lb);
lv.addEventListener('wheel',function(e){e.preventDefault();var r=lv.getBoundingClientRect();zoom(Math.exp(-e.deltaY*.0015),e.clientX-r.left,e.clientY-r.top)},{passive:false});
lv.addEventListener('pointerdown',function(e){lv.setPointerCapture(e.pointerId);P[e.pointerId]={x:e.clientX,y:e.clientY};if(Object.keys(P).length===1)moved=0});
lv.addEventListener('pointermove',function(e){var p=P[e.pointerId];if(!p)return;var ids=Object.keys(P),r=lv.getBoundingClientRect();
  if(ids.length===1){Z.x+=e.clientX-p.x;Z.y+=e.clientY-p.y;moved+=Math.abs(e.clientX-p.x)+Math.abs(e.clientY-p.y);p.x=e.clientX;p.y=e.clientY;apply()}
  else{var q=P[ids.filter(function(i){return +i!==e.pointerId})[0]],d0=Math.hypot(p.x-q.x,p.y-q.y),mx=(p.x+q.x)/2,my=(p.y+q.y)/2;
    p.x=e.clientX;p.y=e.clientY;moved=99;var d1=Math.hypot(p.x-q.x,p.y-q.y),nx=(p.x+q.x)/2,ny=(p.y+q.y)/2;Z.x+=nx-mx;Z.y+=ny-my;
    if(d0>0)zoom(d1/d0,nx-r.left,ny-r.top)}});
['pointerup','pointercancel'].forEach(function(t){lv.addEventListener(t,function(e){delete P[e.pointerId]})});
lv.addEventListener('click',function(e){if(e.target===lv&&moved<6)closeFig()});
document.addEventListener('keydown',function(e){if(lb.hidden)return;if(e.key==='Escape')closeFig();else if(e.key==='+'||e.key==='=')zoom(1.4);else if(e.key==='-')zoom(1/1.4);
  else if(e.key==='Tab'){var b=A('button',lbb),i=b.indexOf(document.activeElement);e.preventDefault();b[(i+(e.shiftKey?b.length-1:1))%b.length].focus()}});
addEventListener('resize',function(){if(!lb.hidden)fit()});
A('.fig',main).forEach(function(f){
  var gs=A('svg,img',f).filter(function(g){return !g.closest('.katex')&&!(g.parentNode.closest('svg'))});if(!gs.length)return;
  gs.forEach(function(g){g.classList.add('zoomable');g.addEventListener('click',function(){if(!(masked&&g.closest('.mk:not(.up)')))openFig(g,b)})});
  var b=btn('lx zb','🔍 放大',function(){openFig(gs[0],b)});f.appendChild(b);
});

/* ---------- 工具列、目錄、位置 ---------- */
var tools=el('span','lx tools'),bToc=btn('','☰ 目錄',function(){if(innerWidth>=1240){UI.side=root.classList.contains('side')?0:1;saveUI();side()}else drawer(!root.classList.contains('drawer'))},'章節目錄'),
  bQuick=btn('qk','⚡ 急救版',function(){quick(!root.classList.contains('kx'))},'只留主張、流程圖、陷阱、因果鏈、自我檢測'),
  bMask=btn('','🙈 遮住範例',function(){mask(!masked)},'把手算範例的算式遮起來，先自己想第一步'),
  bMore=btn('','💾 進度',function(){dlg.hidden=false;$('.dm',dlg).textContent='';$('textarea',dlg).value='';$('.dx',dlg).focus()},'匯出、匯入或清除講義進度');
[bToc,bQuick,bMask,bMore].forEach(function(b){tools.appendChild(b)});
nav.insertBefore(tools,nav.firstChild);
/* 同一類有好幾本時按鈕只留圖示＋冊名，導覽列才放得進一排 */
['📗 教科書：','🃏 閃卡：'].forEach(function(k){var a=A('a',nav).filter(function(x){return x.textContent.indexOf(k)===0});
  if(a.length>1)a.forEach(function(x){x.title=x.textContent.slice(3);x.textContent=x.textContent.replace(k,k.slice(0,3))})});
var toc=el('aside','lx toc','<div class="th"><b>'+D.u+'</b></div>',{'aria-label':'章節目錄'});
$('.th',toc).appendChild(btn('','✕',function(){if(root.classList.contains('drawer'))drawer(false);else{UI.side=0;saveUI();side()}},'收起目錄'));
var tl={};
secs.forEach(function(s){var a=el('a');a.href='#'+s.id;a.textContent=label(s);a.appendChild(el('small'));
  var off=s.classList.contains('kx-off');if(off)a.className='kx-off';toc.appendChild(a);tl[s.id]=a});
document.body.appendChild(toc);
var veil=el('div','lx veil');veil.addEventListener('click',function(){drawer(false)});document.body.appendChild(veil);
function drawer(on){root.classList.toggle('drawer',on);if(on){var c=current();if(c&&tl[c.id])tl[c.id].scrollIntoView({block:'center'})}}
function side(){var on=innerWidth>=1240&&UI.side!==0;root.classList.toggle('side',on);if(innerWidth>=1240)drawer(false);bToc.setAttribute('aria-pressed',on);measure()}
function badge(){if(!tl)return;var s=LC.stat(D.u,keys,D.x);
  if(qSec&&tl[qSec.id])$('small',tl[qSec.id]).textContent=s.qok+s.qbad?' '+s.qok+'/'+s.qn+(s.qbad?' ⚠️'+s.qbad:''):'';
  if(stars[0]){var x=stars[0].el.closest('section').id;if(tl[x])$('small',tl[x]).textContent=s.xok+s.xbad?' '+s.xok+'/'+s.xn+(s.xbad?' ⚠️'+s.xbad:''):''}}
var pbar=el('div','lx pbar'),pill=el('div','lx pill'),pName=btn('pn','',function(){innerWidth>=1240&&!root.classList.contains('side')?bToc.click():drawer(!root.classList.contains('drawer'))},'打開目錄'),
  pBack=btn('pb','↩ 返回',function(){var y=back.pop();if(y!=null)scrollTo(0,y);pBack.hidden=!back.length},'回到剛才點 § 的地方'),back=[];
pBack.hidden=true;pill.appendChild(pBack);pill.appendChild(pName);
pill.appendChild(btn('','↑ 頂部',function(){scrollTo(0,0)}));document.body.appendChild(pbar);document.body.appendChild(pill);
var tst=el('div','lx toast','',{role:'status'}),tt;document.body.appendChild(tst);
function toast(s){tst.textContent=s;tst.classList.add('on');clearTimeout(tt);tt=setTimeout(function(){tst.classList.remove('on')},4200)}
function measure(){root.style.setProperty('--nh',nav.offsetHeight+'px')}
function current(){var y=nav.offsetHeight+90,c=null;secs.forEach(function(s){if(s.offsetParent!==null&&s.getBoundingClientRect().top<=y)c=s});return c}
var saved=LC.pos(D.u),lastS='',tick0=0,ready=false,sv;
function tick(){
  tick0=0;var c=current(),h=root.scrollHeight-innerHeight,p=h>0?Math.min(100,Math.round(scrollY/h*100)):0;
  pbar.style.width=p+'%';pill.classList.toggle('on',scrollY>500);
  pName.textContent=(c?label(c):'開頭')+'　'+p+'%';
  if(lastS!==(c&&c.id)){lastS=c&&c.id;for(var k in tl)tl[k].classList.toggle('on',k===lastS);
    if(root.classList.contains('side')&&c&&tl[c.id]){var a=tl[c.id];if(a.offsetTop<toc.scrollTop+40||a.offsetTop>toc.scrollTop+toc.clientHeight-60)toc.scrollTop=a.offsetTop-toc.clientHeight/2}}
  if(ready&&c&&c!==secs[0]&&!root.classList.contains('kx')){clearTimeout(sv);sv=setTimeout(function(){LC.pos(D.u,c.id,p)},800)}
}
addEventListener('scroll',function(){if(!tick0)tick0=requestAnimationFrame(tick)},{passive:true});
addEventListener('resize',function(){side();tick()});
/* 連到急救版裡被收起來的地方時，先切回完整版 */
function go(e){if(!e)return;if(e.offsetParent===null&&root.classList.contains('kx')){quick(false,true);toast('這一段不在急救版裡，已切回完整版')}
  e.scrollIntoView();var h=isHead(e)?e:$('h2',e);if(h){h.classList.remove('flash');void h.offsetWidth;h.classList.add('flash')}}
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;var t=document.getElementById(a.getAttribute('href').slice(1));if(!t)return;
  e.preventDefault();if(a.classList.contains('sx')){back.push(scrollY);pBack.hidden=false}drawer(false);
  try{history.replaceState(null,'',a.getAttribute('href'))}catch(x){}go(t);tick()});

/* 進度碼 */
var dlg=el('div','lx dlg','<div class="db" role="dialog" aria-modal="true" aria-label="講義進度"><b>講義進度</b><p>存在這台裝置的瀏覽器裡。換裝置時，在舊裝置按「複製進度碼」，到新裝置貼上匯入。五科一起匯出；閃卡進度另外在閃卡頁匯出。</p><textarea rows="4" aria-label="講義進度碼" placeholder="在這裡貼上 EWLC1 開頭的進度碼"></textarea><p class="dm" role="status"></p><div class="dr"></div></div>');dlg.hidden=true;
[['複製進度碼',function(){var d=LC.dump(),t=$('textarea',dlg);if(!d.n){$('.dm',dlg).textContent='還沒有進度可以匯出';return}
    t.value=d.code;t.select();var ok=function(){$('.dm',dlg).textContent='已複製（'+d.n+' 筆）'},no=function(){try{document.execCommand('copy')?ok():0}catch(e){}if(!$('.dm',dlg).textContent)$('.dm',dlg).textContent='請自行複製上面的文字'};
    navigator.clipboard&&isSecureContext?navigator.clipboard.writeText(d.code).then(ok,no):no()}],
 ['匯入',function(){var r=LC.restore($('textarea',dlg).value);$('.dm',dlg).textContent=r.err||'讀到 '+r.n+' 筆，更新 '+r.ch+' 筆';if(!r.err){drawTests();drawStars()}}],
 ['清除本單元進度',function(e){var b=e.target;if(b.getAttribute('data-c')){LC.clear(D.u,D.x);b.removeAttribute('data-c');b.textContent='清除本單元進度';drawTests();drawStars();$('.dm',dlg).textContent='已清除 '+D.u+' 的進度'}
    else{b.setAttribute('data-c',1);b.textContent='再按一次確定清除'}}],
 ['關閉',function(){dlg.hidden=true;bMore.focus()}]].forEach(function(x,i){$('.dr',dlg).appendChild(btn(i===3?'dx':'',x[0],x[1]))});
dlg.addEventListener('click',function(e){if(e.target===dlg)dlg.hidden=true});
document.addEventListener('keydown',function(e){if(e.key==='Escape'){if(!dlg.hidden){dlg.hidden=true;bMore.focus()}else if(root.classList.contains('drawer'))drawer(false)}});
document.body.appendChild(dlg);

drawTests();drawStars();side();
addEventListener('storage',function(){drawTests();drawStars()});
var h=location.hash.slice(1),target=h&&document.getElementById(h);
if(h==='quick')quick(true,true);
else if(target)setTimeout(function(){go(target)},0);
else if(/^s\d+-/.test(h)&&(target=document.getElementById(h.split('-')[0])))setTimeout(function(){go(target)},0);
else if(saved&&scrollY<200){var ss=document.getElementById(saved.s);if(ss){
  var rs=el('div','lx resume','<span></span>');$('span',rs).textContent='上次讀到「'+label(ss)+'」（'+saved.p+'%）';
  rs.appendChild(btn('','接著讀',function(){rs.remove();go(ss)}));rs.appendChild(btn('rx','✕',function(){rs.remove()},'不用'));document.body.appendChild(rs)}}
measure();tick();setTimeout(function(){ready=true},600);
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(measure);
window.LEC={refs:at,quick:quick,mask:mask};
});
})();
