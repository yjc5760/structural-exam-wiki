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
