/* 講義進度的唯一讀寫處：併入各科 study/assets/lecture.js（add_material_links.py），也嵌進起點頁（build_start.py）；勿在別處另寫一份。
   localStorage「ew_lec_v1」＝{v:1, u:{單元:{s,p,t}}, q:{單元:{自測代碼:{g,t}}}, x:{題號:{g,t}}}
   u 上次讀到：s 節 id、p 全頁百分比；q 自我檢測：g 1 卡住 2 講得出來；x 精選題：g 1 卡關 2 寫對；t 最後更新（分）。
   精選題以題號記，同一題出現在兩份講義時共用。閃卡進度另存 ew_fc_v2（flashcards_store.js），兩者互不讀寫。 */
var LC=(function(){
var K='ew_lec_v1',B=36;
function now(){return Math.floor(Date.now()/6e4)}
function load(){var o=null;try{o=JSON.parse(localStorage.getItem(K))}catch(e){}
  if(!o||typeof o!=='object')o={};o.v=1;['u','q','x'].forEach(function(k){if(!o[k]||typeof o[k]!=='object')o[k]={}});return o}
function put(o){try{localStorage.setItem(K,JSON.stringify(o));return true}catch(e){return false}}
function set(m,k,g){if(g)m[k]={g:g,t:now()};else delete m[k]}
function pos(u,s,p){var o=load();if(s===undefined)return o.u[u]||null;o.u[u]={s:s,p:p,t:now()};put(o)}
function q(u,k,g){var o=load(),m=o.q[u]||(o.q[u]={});if(g===undefined)return m[k]?m[k].g:0;set(m,k,g);put(o)}
function x(id,g){var o=load();if(g===undefined)return o.x[id]?o.x[id].g:0;set(o.x,id,g);put(o)}
/* 單元小計。keys 自測代碼、ids 精選題號 */
function stat(u,keys,ids){var o=load(),m=o.q[u]||{},r={pos:o.u[u]||null,qn:keys.length,qok:0,qbad:0,xn:ids.length,xok:0,xbad:0};
  keys.forEach(function(k){if(m[k]){if(m[k].g===2)r.qok++;else r.qbad++}});
  ids.forEach(function(i){if(o.x[i]){if(o.x[i].g===2)r.xok++;else r.xbad++}});return r}
function clear(u,ids){var o=load();delete o.u[u];delete o.q[u];ids.forEach(function(i){delete o.x[i]});put(o)}
/* 進度碼：EWLC1|u.單元.節.百分比.時間|q.單元.代碼.g.t|x.題號.g.t|…|總筆數（數字 36 進位）。五科一起匯出 */
function dump(){var o=load(),a=[],n36=function(v){return (v||0).toString(B)};
  Object.keys(o.u).sort().forEach(function(u){var r=o.u[u];a.push(['u',u,r.s,n36(r.p),n36(r.t)].join('.'))});
  Object.keys(o.q).sort().forEach(function(u){Object.keys(o.q[u]).forEach(function(k){var r=o.q[u][k];a.push(['q',u,k,n36(r.g),n36(r.t)].join('.'))})});
  Object.keys(o.x).sort().forEach(function(i){var r=o.x[i];a.push(['x',i,n36(r.g),n36(r.t)].join('.'))});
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
    m=/^x\.([A-Z]{2}-\d{4}-\d+)\.([12])\.([0-9a-z]{1,8})$/.exec(p[i]);
    if(!m)return bad;
    got.push(['x',m[1],{g:+m[2],t:parseInt(m[3],B)}]);
  }
  if(got.length!==parseInt(p[p.length-1],B))return {err:'進度碼少了一截，沒有匯入'};
  var o=load(),ch=0;
  got.forEach(function(r){var d=r[0]==='q'?(o.q[r[3]]||(o.q[r[3]]={})):o[r[0]];if(!d[r[1]]||r[2].t>d[r[1]].t){d[r[1]]=r[2];ch++}});
  if(!put(o))return {err:'瀏覽器不讓本頁存資料，沒有匯入'};
  return {n:got.length,ch:ch};
}
return {pos:pos,q:q,x:x,stat:stat,clear:clear,dump:dump,restore:restore};
})();
