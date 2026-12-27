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
