/* 單元總覽公式默寫紀錄的唯一讀寫處：嵌進單元總覽（build_unit_page.py）與起點頁（build_start.py）；勿在別處另寫一份。
   localStorage「ew_un_v1」＝{v:1, f:{單元:{公式代碼:{g,t}}}}：g 1 寫錯待重背 2 默寫正確；t 最後更新（分）。
   公式代碼由公式名稱算出（study_links.formula_id）。考題打卡不在這裡：與講義共用 ew_lec_v1（lecture_store.js 的 LC.x），同一題只有一份紀錄。 */
var UN=(function(){
var K='ew_un_v1',B=36;
function load(){var o=null;try{o=JSON.parse(localStorage.getItem(K))}catch(e){}
  if(!o||typeof o!=='object')o={};o.v=1;if(!o.f||typeof o.f!=='object')o.f={};return o}
function put(o){try{localStorage.setItem(K,JSON.stringify(o));return true}catch(e){return false}}
function f(u,k,g){var o=load(),m=o.f[u]||(o.f[u]={});if(g===undefined)return m[k]?m[k].g:0;
  if(g)m[k]={g:g,t:Math.floor(Date.now()/6e4)};else delete m[k];put(o)}
function stat(u,keys){var m=load().f[u]||{},s={n:keys.length,ok:0,bad:0};
  keys.forEach(function(k){if(m[k]){if(m[k].g===2)s.ok++;else s.bad++}});return s}
/* 進度碼：EWUN1|單元.代碼.g.時間|…|總筆數（數字 36 進位）。五科一起匯出 */
function dump(){var o=load(),a=[];
  Object.keys(o.f).sort().forEach(function(u){Object.keys(o.f[u]).forEach(function(k){var r=o.f[u][k];a.push([u,k,r.g,(r.t||0).toString(B)].join('.'))})});
  return {code:['EWUN1'].concat(a,a.length.toString(B)).join('|'),n:a.length}}
/* 匯入是合併：同一條留時間較新的；格式或筆數不對就整份不收 */
function restore(s){
  var p=String(s).replace(/\s+/g,'').split('|'),got=[];
  if(p.length<2||p[0]!=='EWUN1')return {err:'這不是單元總覽進度碼（開頭應為 EWUN1）'};
  for(var i=1;i<p.length-1;i++){var m=/^([A-Z]{2}-U\d+-\d+)\.([0-9a-f]{4,16})\.([12])\.([0-9a-z]{1,8})$/.exec(p[i]);
    if(!m)return {err:'進度碼不完整或被改過，沒有匯入'};got.push([m[1],m[2],{g:+m[3],t:parseInt(m[4],B)}])}
  if(got.length!==parseInt(p[p.length-1],B))return {err:'進度碼少了一截，沒有匯入'};
  var o=load(),ch=0;
  got.forEach(function(r){var d=o.f[r[0]]||(o.f[r[0]]={});if(!d[r[1]]||r[2].t>d[r[1]].t){d[r[1]]=r[2];ch++}});
  if(!put(o))return {err:'瀏覽器不讓本頁存資料，沒有匯入'};
  return {n:got.length,ch:ch};
}
return {f:f,stat:stat,dump:dump,restore:restore};
})();
