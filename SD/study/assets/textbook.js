/* 由 scripts/build_textbook.py 產生，勿直接改；正本是 scripts/textbook_store.js、scripts/textbook_app.js */
/* 教科書進度的唯一讀寫處：併入各科 study/assets/textbook.js（build_textbook.py），也嵌進起點頁（build_start.py）；勿在別處另寫一份。
   localStorage「ew_tb_v1」＝{v:1, b:{冊:{c,p,t}}, r:{冊:{章:{t}}}, q:{冊:{題目代碼:{g,t}}}}，冊＝檔名去掉 textbook- 與 .html（SS-U1-1-tension）
   b 上次讀到：c 章 id、p 全書百分比；r 標為讀完的章；q 蓋住重推：g 1 卡住 2 推得出來；t 最後更新（分）。
   與閃卡 ew_fc_v2（flashcards_store.js）、講義 ew_lec_v1（lecture_store.js）各自獨立，互不讀寫。 */
var TB=(function(){
var K='ew_tb_v1',B=36;
function now(){return Math.floor(Date.now()/6e4)}
function load(){var o=null;try{o=JSON.parse(localStorage.getItem(K))}catch(e){}
  if(!o||typeof o!=='object')o={};o.v=1;['b','r','q'].forEach(function(k){if(!o[k]||typeof o[k]!=='object')o[k]={}});return o}
function put(o){try{localStorage.setItem(K,JSON.stringify(o));return true}catch(e){return false}}
function pos(b,c,p){var o=load();if(c===undefined)return o.b[b]||null;o.b[b]={c:c,p:p,t:now()};put(o)}
function read(b,c,on){var o=load(),m=o.r[b]||(o.r[b]={});if(on===undefined)return !!m[c];if(on)m[c]={t:now()};else delete m[c];put(o)}
function q(b,k,g){var o=load(),m=o.q[b]||(o.q[b]={});if(g===undefined)return m[k]?m[k].g:0;if(g)m[k]={g:g,t:now()};else delete m[k];put(o)}
/* 一冊小計。chs 章 id、keys 題目代碼 */
function stat(b,chs,keys){var o=load(),r=o.r[b]||{},m=o.q[b]||{},s={pos:o.b[b]||null,cn:chs.length,cok:0,qn:keys.length,qok:0,qbad:0};
  chs.forEach(function(c){if(r[c])s.cok++});keys.forEach(function(k){if(m[k]){if(m[k].g===2)s.qok++;else s.qbad++}});return s}
function clear(b){var o=load();delete o.b[b];delete o.r[b];delete o.q[b];put(o)}
/* 進度碼：EWTB1|b.冊.章.百分比.時間|r.冊.章.時間|q.冊.代碼.g.時間|…|總筆數（數字 36 進位）。五科一起匯出 */
function dump(){var o=load(),a=[],n=function(v){return (v||0).toString(B)};
  Object.keys(o.b).sort().forEach(function(b){var r=o.b[b];a.push(['b',b,r.c,n(r.p),n(r.t)].join('.'))});
  Object.keys(o.r).sort().forEach(function(b){Object.keys(o.r[b]).forEach(function(c){a.push(['r',b,c,n(o.r[b][c].t)].join('.'))})});
  Object.keys(o.q).sort().forEach(function(b){Object.keys(o.q[b]).forEach(function(k){var r=o.q[b][k];a.push(['q',b,k,n(r.g),n(r.t)].join('.'))})});
  return {code:['EWTB1'].concat(a,n(a.length)).join('|'),n:a.length}}
/* 匯入是合併：同一項留時間較新的；格式或筆數不對就整份不收 */
function restore(s){
  var p=String(s).replace(/\s+/g,'').split('|'),bad={err:'進度碼不完整或被改過，沒有匯入'},got=[],BK='([A-Z]{2}-U\\d+-\\d+(?:-[a-z]+)?)',
    R={b:new RegExp('^b\\.'+BK+'\\.(ch\\d+)\\.([0-9a-z]{1,2})\\.([0-9a-z]{1,8})$'),r:new RegExp('^r\\.'+BK+'\\.(ch\\d+)\\.([0-9a-z]{1,8})$'),
       q:new RegExp('^q\\.'+BK+'\\.([0-9a-f]{4,16})\\.([12])\\.([0-9a-z]{1,8})$')};
  if(p[0]==='EWFC2')return {err:'這是閃卡的進度碼，請到閃卡頁匯入'};
  if(p[0]==='EWLC1')return {err:'這是觀念講義的進度碼，請到講義頁匯入'};
  if(p.length<2||p[0]!=='EWTB1')return {err:'這不是教科書進度碼（開頭應為 EWTB1）'};
  for(var i=1;i<p.length-1;i++){
    var k=p[i].charAt(0),m=R[k]&&R[k].exec(p[i]);if(!m)return bad;
    if(k==='b')got.push([k,m[1],null,{c:m[2],p:Math.min(100,parseInt(m[3],B)),t:parseInt(m[4],B)}]);
    else if(k==='r')got.push([k,m[1],m[2],{t:parseInt(m[3],B)}]);
    else got.push([k,m[1],m[2],{g:+m[3],t:parseInt(m[4],B)}]);
  }
  if(got.length!==parseInt(p[p.length-1],B))return {err:'進度碼少了一截，沒有匯入'};
  var o=load(),ch=0;
  got.forEach(function(r){var d=r[2]===null?o[r[0]]:(o[r[0]][r[1]]||(o[r[0]][r[1]]={})),k=r[2]===null?r[1]:r[2];if(!d[k]||r[3].t>d[k].t){d[k]=r[3];ch++}});
  if(!put(o))return {err:'瀏覽器不讓本頁存資料，沒有匯入'};
  return {n:got.length,ch:ch};
}
return {pos:pos,read:read,q:q,stat:stat,clear:clear,dump:dump,restore:restore};
})();
/* 教科書的閱讀功能（五科 38 冊共用；正本在 scripts/，由 build_textbook.py 併上 textbook_store.js 後放到各科 study/assets/textbook.js）。
   print_pdf.py 以列印媒體開頁，整支不執行，所以完整版 PDF 與沒有本檔時相同。本文不改寫，介面全部在載入後加上（class 含 lx，列印不出現）。
   靠這些標記運作：section#chN、.derive>p>.st、.rebuild、details[data-k]、第 0 章 h3[data-cs]、<template id="tb-seed">（沒有第 0 章的下冊）。
   點圖放大、目錄、進度碼視窗與 lecture_app.js 同一套寫法，改其中一份時請一併看另一份。 */
(function(){
if(matchMedia('print').matches)return;
var root=document.documentElement,UI={},FZ=[.88,1,1.14,1.3,1.5];
try{UI=JSON.parse(localStorage.getItem('ew_tb_ui'))||{}}catch(e){}
function saveUI(){try{localStorage.setItem('ew_tb_ui',JSON.stringify(UI))}catch(e){}}
function font(){root.style.setProperty('--fz',FZ[UI.fz]||1)}
if(!(UI.fz>=0&&UI.fz<FZ.length))UI.fz=1;
root.classList.add('lx-on');font();
document.addEventListener('DOMContentLoaded',function(){
var D={};try{D=JSON.parse(document.getElementById('tb-data').textContent)}catch(e){return}
var $=function(s,r){return (r||document).querySelector(s)},A=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var main=$('main'),nav=$('nav');
function el(tag,cls,html,attrs){var e=document.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;
  for(var k in attrs||{})e.setAttribute(k,attrs[k]);return e}
function btn(cls,html,fn,title){var b=el('button',cls,html,{type:'button'});if(title)b.title=title;b.addEventListener('click',fn);return b}
var secs=A('section[id^=ch]',main),chs=secs.map(function(s){return s.id}),view='full';
function label(s){return D.n[s.id]||s.id}
function shown(e){return e.getClientRects().length>0}
var tst=el('div','lx toast','',{role:'status'}),tt;document.body.appendChild(tst);
function toast(s){tst.textContent=s;tst.classList.add('on');clearTimeout(tt);tt=setTimeout(function(){tst.classList.remove('on')},4200)}
/* 版面會變高變矮的動作：讓 e 停在原來的螢幕高度 */
function hold(e,fn){var y=e&&e.getBoundingClientRect().top;fn();if(e&&shown(e))scrollBy({top:e.getBoundingClientRect().top-y,behavior:'instant'})}

/* ---------- 推導遮罩：留第一步，其餘一步一步揭露 ---------- */
var DV=[],masked=false;
A('.derive',main).forEach(function(d){
  var g=[],pre=true;
  [].forEach.call(d.children,function(c){
    if($('.st',c)){g.push([c]);pre=false}else if(!pre)g[g.length-1].push(c)});
  if(g.length<2)return;
  var x={d:d,g:g,n:g.length},bar=el('div','lx dvb');
  x.next=btn('dn','',function(){step(x)});x.all=btn('','全部顯示',function(){cover(x,x.g.length)});
  x.hide=btn('','🧪 遮住自己推',function(){cover(x,1);x.d.focus({preventScroll:true})},'只留第一步，後面自己推，再一步一步揭露');
  [x.next,x.all,x.hide].forEach(function(b){bar.appendChild(b)});d.insertBefore(bar,d.firstChild);
  d.addEventListener('click',function(e){if(x.n<x.g.length&&!e.target.closest('a,button')&&String(getSelection())==='')step(x)});
  d.addEventListener('keydown',function(e){if(e.target===d&&x.n<x.g.length&&(e.key===' '||e.key==='Enter')){e.preventDefault();step(x)}});
  DV.push(x);cover(x,g.length);
});
function cover(x,n){
  x.n=n;var on=n<x.g.length;
  x.g.forEach(function(g,i){g.forEach(function(c){c.classList.toggle('dk',i>=n);if(i>=n)c.setAttribute('aria-hidden','true');else c.removeAttribute('aria-hidden')})});
  x.d.classList.toggle('dv-on',on);if(on)x.d.tabIndex=0;else x.d.removeAttribute('tabindex');
  x.next.hidden=x.all.hidden=!on;x.hide.hidden=on;
  if(on)x.next.innerHTML='下一步 '+$('.st',x.g[n][0]).textContent;
}
function step(x){var f=document.activeElement===x.next;cover(x,x.n+1);if(f&&x.next.hidden)x.hide.focus({preventScroll:true})}
function mask(on){
  masked=on;DV.forEach(function(x){cover(x,on?1:x.g.length)});
  bMask.setAttribute('aria-pressed',on);bMask.innerHTML=on?'👁 顯示推導':'🧪 遮住推導';
  toast(on?'全書 '+DV.length+' 個推導只留第一步。先在紙上推，再點推導框或按空白鍵看下一步':'推導已全部顯示');
}

/* ---------- 種子小抄 ---------- */
/* 取一個 h3[data-cs] 底下到下一個 h3 為止的內容。full：重建卡總覽用；否則是小抄，只留表格與參數 */
var src=$('#tb-seed'),heads=A('h3[data-cs]',src?src.content:main);
function block(h){var out=[],e=h.nextElementSibling;while(e&&e.tagName!=='H3'){out.push(e);e=e.nextElementSibling}return out}
function keepIn(h,e){var k=h.getAttribute('data-cs');return !e.matches('.lx,.trap,.why,.note')&&(k==='demo'||!e.matches('.fig'))&&!(k==='seed'&&e.tagName==='P')}
function copy(list,box){list.forEach(function(e){var c=e.cloneNode(true);if(c.id)c.removeAttribute('id');A('.lx',c).forEach(function(x){x.remove()});
    A('.zoomable',c).forEach(function(x){x.classList.remove('zoomable')});box.appendChild(c)});
  if(src&&window.renderMathInElement)renderMathInElement(box,{delimiters:[{left:'$$',right:'$$',display:true},{left:'\\(',right:'\\)',display:false}],throwOnError:false})}
var cheat=el('aside','lx cheat','<div class="th"><b>🌱 種子／示範小抄</b></div><div class="cb"></div>',{'aria-label':'種子與示範小抄'}),bCheat;
$('.th',cheat).appendChild(btn('','✕ 收起',function(){sheet(false);bCheat.focus()}));cheat.hidden=true;document.body.appendChild(cheat);
function sheet(on){
  var b=$('.cb',cheat);
  if(on&&!b.firstChild){
    heads.forEach(function(h){copy([h].concat(block(h).filter(function(e){return keepIn(h,e)})),b)});
    b.appendChild(src?el('p','note','內容取自<a href="'+src.getAttribute('data-from')+'" target="_blank">上冊第 0 章</a>'):el('p','note','內容取自<a href="#ch0">第 0 章</a>'));
  }
  hold(current(),function(){cheat.hidden=!on;root.classList.toggle('ct',on)});bCheat.setAttribute('aria-expanded',on);
}

/* ---------- 蓋住重推：自評與篩選 ---------- */
var tests=A('details[data-k]',main),keys=tests.map(function(d){return d.getAttribute('data-k')}),F=0,dBar;
function drawTests(){
  var s=TB.stat(D.b,chs,keys),n=0;
  tests.forEach(function(d){var g=TB.q(D.b,d.getAttribute('data-k'));d.setAttribute('data-g',g);
    A('.qg button',d).forEach(function(b){b.setAttribute('aria-pressed',+b.value===g)});
    var off=view==='dojo'&&(F===1&&g!==1||F===2&&g===2)&&!d.hasAttribute('data-now');d.classList.toggle('lx-hide',off);if(!off)n++});
  secs.forEach(function(x){x.classList.toggle('lx-hide',view==='dojo'&&F>0&&!$('details[data-k]:not(.lx-hide)',x))});
  if(dBar){$('.qs',dBar).textContent='推得出來 '+s.qok+'｜卡住 '+s.qbad+'｜共 '+s.qn+' 題'+(F?'，顯示 '+n+' 題':'');
    A('.fl',dBar).forEach(function(b,i){b.setAttribute('aria-pressed',i===F)});$('.none',dBar).hidden=n>0}
  badge();
}
tests.forEach(function(d){
  var r=el('div','lx qg','<span>蓋住答案推得出來嗎？</span>');
  [[2,'✅ 推得出來'],[1,'⚠️ 卡住']].forEach(function(x){var b=btn('',x[1],function(){
    var k=d.getAttribute('data-k');if(F)d.setAttribute('data-now','');TB.q(D.b,k,TB.q(D.b,k)===x[0]?0:x[0]);drawTests()});b.value=x[0];r.appendChild(b)});
  d.appendChild(r)});

/* ---------- 三種視圖：完整精讀／重建卡總覽／蓋住重推道場 ---------- */
var marks={},SUM=/種子|流程|流水線|公式卡|數字卡|骨架總表|五種變形/;
function mark(v){
  if(marks[v])return;marks[v]=1;
  var keep=[],add=function(e){if(keep.indexOf(e)<0)keep.push(e)};
  if(v==='cards'){
    if(src){ /* 下冊沒有第 0 章：把上冊的種子表、數字小卡放到最前面（只在這個視圖出現） */
      var box=el('section','cs-in','<h2 class="k">種子表（取自上冊第 0 章）</h2>');
      heads.forEach(function(h){if(h.getAttribute('data-cs')!=='demo')copy([h].concat(block(h).filter(function(e){return keepIn(h,e)})),box)});
      main.insertBefore(box,secs[0]);
    }else heads.forEach(function(h){if(h.getAttribute('data-cs')!=='demo'){add(h);block(h).forEach(function(e){if(keepIn(h,e))add(e)})}});
    A('.rebuild',main).forEach(function(e){if(!e.closest('#ch0'))add(e)}); /* 第 0 章的是格式示範 */
    var last=secs[secs.length-1];
    A('h3',last).forEach(function(h){if(SUM.test(h.textContent)&&!/綜合重建|精選/.test(h.textContent)){add(h);block(h).forEach(function(e){if(!e.matches('.lx'))add(e)})}});
  }else tests.forEach(function(d){add(d);
    /* 綜合重建練習的「答案」摺疊：題目寫在前面的 .box，一起留下 */
    if(!/^\s*(?:[QR]\s?\d|練習)/.test($('summary',d).textContent)){var p=d.previousElementSibling;while(p&&p.matches('details,.lx'))p=p.previousElementSibling;if(p&&p.matches('.box'))add(p)}});
  secs.forEach(function(s){if(keep.some(function(k){return s.contains(k)}))add($('h2',s))});
  (function walk(e){[].forEach.call(e.children,function(c){
    if(keep.indexOf(c)>=0||c.matches('.lx,.cs-in'))return;
    if(keep.some(function(k){return c.contains(k)}))walk(c);else c.classList.add('off-'+v)})})(main);
}
var strip=el('div','lx strip','<span></span>',{role:'status'});strip.hidden=true;
strip.appendChild(btn('','🖨️ 列印這個視圖',function(){print()},'只印出目前看到的內容'));strip.appendChild(btn('','回完整版',function(){setView('full')}));
main.insertBefore(strip,main.firstChild);
if(tests.length){
  dBar=el('div','lx bar dojo','<b>顯示</b>');
  ['全部','只看卡住的','還沒過關的'].forEach(function(t,i){dBar.appendChild(btn('fl',t,function(){F=i;tests.forEach(function(d){d.removeAttribute('data-now');d.open=false});drawTests()}))});
  dBar.appendChild(btn('','全部收合',function(){tests.forEach(function(d){d.open=false})}));
  dBar.appendChild(btn('','全部展開',function(){tests.forEach(function(d){d.open=true})}));
  dBar.appendChild(el('span','qs'));dBar.appendChild(el('span','none','沒有符合的題目'));main.insertBefore(dBar,strip.nextSibling);
}
function setView(v,stay){
  if(v===view)return;
  if(v!=='full')mark(v);
  var c=stay?null:current(),i=c?secs.indexOf(c):0;
  view=v;root.classList.toggle('v-cards',v==='cards');root.classList.toggle('v-dojo',v==='dojo');
  if(v==='dojo')tests.forEach(function(d){d.open=false});else F=0;
  strip.hidden=v==='full';
  $('span',strip).innerHTML=v==='cards'?'🧩 <b>重建卡總覽</b>：種子表、各章 30 秒重建卡、最後一章的種子樹、流程圖和公式卡。':'🙈 <b>蓋住重推道場</b>：拿一張白紙，每題先自己推，再點開核對、按自評。';
  A('button',vs).forEach(function(b){b.setAttribute('aria-pressed',b.value===v)});
  drawTests();measure();
  if(!stay){while(i<secs.length&&!shown(secs[i]))i++;if(i>0&&secs[i])secs[i].scrollIntoView({behavior:'instant'});else scrollTo(0,0)}
  try{history.replaceState(null,'',v==='full'?location.pathname+location.search:'#'+v)}catch(e){}
  tick();
}
/* 列印：完整版展開全部答案（與本頁 PDF 相同）；另兩個視圖照畫面印 */
var opened=[];
addEventListener('beforeprint',function(){if(view==='full')opened=A('details',main).filter(function(d){return !d.open&&(d.open=true)})});
addEventListener('afterprint',function(){opened.forEach(function(d){d.open=false});opened=[]});

/* ---------- 點圖放大（同 lecture_app.js） ---------- */
var lb=el('div','lx lb','<div class="lbv"></div>',{role:'dialog','aria-modal':'true','aria-label':'圖片放大'}),lv=$('.lbv',lb),Z={s:1,x:0,y:0},P={},lbFrom=null,moved=0;lb.hidden=true;
function apply(){lv.firstChild.style.transform='translate('+Z.x+'px,'+Z.y+'px) scale('+Z.s+')'}
function zoom(f,cx,cy){var n=Math.min(12,Math.max(.5,Z.s*f));f=n/Z.s;var r=lv.getBoundingClientRect();if(cx==null){cx=r.width/2;cy=r.height/2}
  Z.x=cx-(cx-Z.x)*f;Z.y=cy-(cy-Z.y)*f;Z.s=n;apply()}
function fit(){var g=lv.firstChild,r=lv.getBoundingClientRect(),k=Math.min(r.width/g._w,r.height/g._h)*.97;
  g.style.width=g._w*k+'px';g.style.height=g._h*k+'px';Z={s:1,x:(r.width-g._w*k)/2,y:(r.height-g._h*k)/2};apply()}
function openFig(g,from){
  var c=g.cloneNode(true),vb=g.viewBox&&g.viewBox.baseVal,r=g.getBoundingClientRect();
  c._w=vb&&vb.width||r.width;c._h=vb&&vb.height||r.height;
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
addEventListener('resize',function(){if(!lb.hidden)fit()});
A('.fig',main).forEach(function(f){var g=$('svg',f);if(!g||g.closest('.katex'))return;
  var b=btn('lx zb','🔍 放大',function(){openFig(g,b)});g.classList.add('zoomable');g.addEventListener('click',function(){openFig(g,b)});f.appendChild(b)});

/* ---------- 工具列、目錄、章節進度 ---------- */
var tools=el('span','lx tools'),vs=el('span','seg','',{role:'group','aria-label':'閱讀視圖'}),
  bToc=btn('','☰ 目錄',function(){if(innerWidth>=1240){UI.side=root.classList.contains('side')?0:1;saveUI();side()}else drawer(!root.classList.contains('drawer'))},'章節目錄'),
  bMask=btn('mk','🧪 遮住推導',function(){hold(current(),function(){mask(!masked)})},'每個推導只留第一步，自己推，再一步一步揭露'),
  bA=btn('','A−',function(){size(-1)},'字小一點'),bB=btn('','A＋',function(){size(1)},'字大一點'),
  bMore=btn('','💾 進度',function(){dlg.hidden=false;$('.dm',dlg).textContent='';$('textarea',dlg).value='';$('.dx',dlg).focus()},'匯出、匯入或清除教科書進度');
[['full','📖 精讀','完整內容'],['cards','🧩 重建卡','考前快速過：種子表、各章重建卡、流程圖、公式卡'],['dojo','🙈 重推','全書「蓋住重推」集中練']].forEach(function(x){
  if(x[0]==='dojo'&&!tests.length)return;var b=btn('',x[1],function(){setView(x[0])},x[2]);b.value=x[0];b.setAttribute('aria-pressed',x[0]==='full');vs.appendChild(b)});
[bToc,vs,bMask,bA,bB,bMore].forEach(function(b){tools.appendChild(b)});if(!DV.length)bMask.hidden=true;
nav.insertBefore(tools,nav.firstChild);
function size(d){var n=Math.max(0,Math.min(FZ.length-1,UI.fz+d));if(n===UI.fz)return;hold(current(),function(){UI.fz=n;saveUI();font();measure()});fz();toast('字級 '+Math.round(FZ[n]*100)+'%')}
function fz(){bA.disabled=UI.fz===0;bB.disabled=UI.fz===FZ.length-1}fz();
var toc=el('aside','lx toc','<div class="th"><b>'+D.b+'</b></div><div class="ts"></div>',{'aria-label':'章節目錄'}),tl={},ends={};
$('.th',toc).appendChild(btn('','✕',function(){if(root.classList.contains('drawer'))drawer(false);else{UI.side=0;saveUI();side()}},'收起目錄'));
secs.forEach(function(s,i){
  var n=$('a[href="#'+s.id+'"]',nav),a=el('a','',n?n.innerHTML:label(s));a.href='#'+s.id;a.appendChild(el('small'));toc.appendChild(a);tl[s.id]=a;
  var e=el('div','lx chend'),b=btn('','',function(){TB.read(D.b,s.id,!TB.read(D.b,s.id));badge()});ends[s.id]=b;e.appendChild(b);
  if(secs[i+1]){var nx=el('a','','下一章：'+label(secs[i+1])+' →');nx.href='#'+secs[i+1].id;e.appendChild(nx)}s.appendChild(e)});
document.body.appendChild(toc);
var veil=el('div','lx veil');veil.addEventListener('click',function(){drawer(false)});document.body.appendChild(veil);
function drawer(on){root.classList.toggle('drawer',on);if(on){var c=current();if(c)tl[c.id].scrollIntoView({block:'center'})}}
function side(){var on=innerWidth>=1240&&UI.side!==0;root.classList.toggle('side',on);if(innerWidth>=1240)drawer(false);bToc.setAttribute('aria-pressed',on);measure()}
function badge(){
  var s=TB.stat(D.b,chs,keys);$('.ts',toc).textContent='已讀 '+s.cok+'/'+s.cn+' 章｜重推 '+s.qok+'/'+s.qn+(s.qbad?'，卡住 '+s.qbad:'');
  secs.forEach(function(x){var ks=A('details[data-k]',x).map(function(d){return d.getAttribute('data-k')}),q=TB.stat(D.b,[],ks),r=TB.read(D.b,x.id);
    $('small',tl[x.id]).textContent=(r?' ✅':'')+(q.qok+q.qbad?' 🙈'+q.qok+'/'+q.qn+(q.qbad?' ⚠️'+q.qbad:''):'');
    ends[x.id].textContent=r?'✅ 這章讀完了（再按取消）':'標記這章讀完';ends[x.id].setAttribute('aria-pressed',r)});
}
var pbar=el('div','lx pbar'),pill=el('div','lx pill'),back=[],
  pBack=btn('pb','↩ 返回',function(){var y=back.pop();if(y!=null)scrollTo(0,y);pBack.hidden=!back.length},'回到剛才點章節連結的地方'),
  pName=btn('pn','',function(){innerWidth>=1240&&!root.classList.contains('side')?bToc.click():drawer(!root.classList.contains('drawer'))},'打開目錄');
bCheat=btn('ck','🌱 小抄',function(){sheet(cheat.hidden)},'種子表、數字小卡、示範構材參數，不離開現在的位置');bCheat.hidden=!heads.length;bCheat.setAttribute('aria-expanded','false');
pBack.hidden=true;[pBack,bCheat,pName,btn('','↑ 頂部',function(){scrollTo(0,0)})].forEach(function(b){pill.appendChild(b)});
document.body.appendChild(pbar);document.body.appendChild(pill);
function measure(){root.style.setProperty('--nh',nav.offsetHeight+'px')}
function current(){var y=nav.offsetHeight+90,c=null;secs.forEach(function(s){if(shown(s)&&s.getBoundingClientRect().top<=y)c=s});return c}
var saved=TB.pos(D.b),lastS='',tick0=0,ready=false,sv;
function tick(){
  tick0=0;var c=current(),h=root.scrollHeight-innerHeight,p=h>0?Math.min(100,Math.round(scrollY/h*100)):0,q=0;
  if(c){var r=c.getBoundingClientRect();q=Math.max(0,Math.min(100,Math.round((nav.offsetHeight+90-r.top)/Math.max(1,r.height-innerHeight+nav.offsetHeight+90)*100)))}
  pbar.style.width=p+'%';pName.textContent=c?label(c)+(view==='full'?'　本章 '+q+'%':''):'開頭';
  if(lastS!==(c&&c.id)){lastS=c&&c.id;for(var k in tl)tl[k].classList.toggle('on',k===lastS);
    if(root.classList.contains('side')&&c){var a=tl[c.id];if(a.offsetTop<toc.scrollTop+40||a.offsetTop>toc.scrollTop+toc.clientHeight-60)toc.scrollTop=a.offsetTop-toc.clientHeight/2}}
  if(ready&&c&&view==='full'&&scrollY>400){clearTimeout(sv);sv=setTimeout(function(){if(view==='full')TB.pos(D.b,c.id,p)},800)}
}
addEventListener('scroll',function(){if(!tick0)tick0=requestAnimationFrame(tick)},{passive:true});
addEventListener('resize',function(){side();tick()});
/* 連到目前視圖收起來的地方時，先切回完整版 */
function go(e){if(!e)return;if(!shown(e)&&view!=='full'){setView('full',true);toast('這一段不在剛才的視圖裡，已切回完整版')}
  e.scrollIntoView();var h=/^H[2-4]$/.test(e.tagName)?e:$('h2',e);if(h){h.classList.remove('flash');void h.offsetWidth;h.classList.add('flash')}}
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;var h=a.getAttribute('href').slice(1),t=document.getElementById(h);if(!t)return;
  e.preventDefault();if(a.closest('main,.cheat')){back.push(scrollY);pBack.hidden=false}drawer(false);
  if(a.closest('.cheat')&&innerWidth<1500)sheet(false);
  go(t);try{history.replaceState(null,'','#'+h)}catch(x){}tick()});

/* ---------- 進度碼 ---------- */
var dlg=el('div','lx dlg','<div class="db" role="dialog" aria-modal="true" aria-label="教科書進度"><b>教科書進度</b><p>存在這台裝置的瀏覽器裡。換裝置時，在舊裝置按「複製進度碼」，到新裝置貼上匯入。五科一起匯出；閃卡、講義的進度在各自頁面匯出。</p><textarea rows="4" aria-label="教科書進度碼" placeholder="在這裡貼上 EWTB1 開頭的進度碼"></textarea><p class="dm" role="status"></p><div class="dr"></div></div>');dlg.hidden=true;
[['複製進度碼',function(){var d=TB.dump(),t=$('textarea',dlg);if(!d.n){$('.dm',dlg).textContent='還沒有進度可以匯出';return}
    t.value=d.code;t.select();var ok=function(){$('.dm',dlg).textContent='已複製（'+d.n+' 筆）'},no=function(){try{document.execCommand('copy')?ok():0}catch(e){}if(!$('.dm',dlg).textContent)$('.dm',dlg).textContent='請自行複製上面的文字'};
    navigator.clipboard&&isSecureContext?navigator.clipboard.writeText(d.code).then(ok,no):no()}],
 ['匯入',function(){var r=TB.restore($('textarea',dlg).value);$('.dm',dlg).textContent=r.err||'讀到 '+r.n+' 筆，更新 '+r.ch+' 筆';if(!r.err)drawTests()}],
 ['清除本冊進度',function(e){var b=e.target;if(b.getAttribute('data-c')){TB.clear(D.b);b.removeAttribute('data-c');b.textContent='清除本冊進度';drawTests();$('.dm',dlg).textContent='已清除 '+D.b+' 的進度'}
    else{b.setAttribute('data-c',1);b.textContent='再按一次確定清除'}}],
 ['關閉',function(){dlg.hidden=true;bMore.focus()}]].forEach(function(x,i){$('.dr',dlg).appendChild(btn(i===3?'dx':'',x[0],x[1]))});
dlg.addEventListener('click',function(e){if(e.target===dlg)dlg.hidden=true});document.body.appendChild(dlg);
document.addEventListener('keydown',function(e){
  if(!lb.hidden){if(e.key==='Escape')closeFig();else if(e.key==='+'||e.key==='=')zoom(1.4);else if(e.key==='-')zoom(1/1.4);
    else if(e.key==='Tab'){var b=A('button',lbb),i=b.indexOf(document.activeElement);e.preventDefault();b[(i+(e.shiftKey?b.length-1:1))%b.length].focus()}return}
  if(e.key!=='Escape')return;
  if(!dlg.hidden){dlg.hidden=true;bMore.focus()}else if(root.classList.contains('drawer'))drawer(false);else if(!cheat.hidden){sheet(false);bCheat.focus({preventScroll:true})}});

drawTests();side();
addEventListener('storage',drawTests);
var h=location.hash.slice(1),target=h&&document.getElementById(h);
if(h==='cards'||h==='dojo')setView(h,true);
else if(target)setTimeout(function(){go(target)},0);
else if(saved&&scrollY<200){var ss=document.getElementById(saved.c);if(ss){
  var rs=el('div','lx resume','<span></span>');$('span',rs).textContent='上次讀到「'+label(ss)+'」（全書 '+saved.p+'%）';
  rs.appendChild(btn('','接著讀',function(){rs.remove();go(ss)}));rs.appendChild(btn('rx','✕',function(){rs.remove()},'不用'));document.body.appendChild(rs)}}
measure();tick();setTimeout(function(){ready=true},600);
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(measure);
});
})();
