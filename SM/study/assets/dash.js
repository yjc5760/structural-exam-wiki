/* 由 scripts/add_material_links.py 產生，勿直接改；正本是 scripts/dash_store.js */
/* 題庫儀表板「已練習／需複習」的唯一讀寫處（2026-12-27）：add_material_links.py 複製成各科 study/assets/dash.js 供 XX/index.html 載入，
   也嵌進起點頁（build_start.py）供進度備份。這是手動標記，和考題打卡（ew_lec_v1，lecture_store.js）意思不同，刻意不合併。
   localStorage 沿用原鍵「xxwiki-progress」＝{題號:1 已練習 2 需複習}（SM 原本就和 RC 共用 rcwiki-progress）；更新時間另存 ew_db_t_v1＝{題號:分}，舊紀錄沒有時間。 */
var DB=(function(){
var B=36,TK='ew_db_t_v1',ALL=['SS','RC','SA','SD','SM','MM'];
function key(s){return (s==='SM'?'rc':s.toLowerCase())+'wiki-progress'}
function read(k){var o=null;try{o=JSON.parse(localStorage.getItem(k))}catch(e){}return o&&typeof o==='object'?o:null}
function put(k,o){try{localStorage.setItem(k,JSON.stringify(o));return true}catch(e){return false}}
/* SA 舊版誤用 RC 的鍵：SA 自己的鍵還不存在時，從那裡把 SA 題搬過來 */
function obj(s){var o=read(key(s));if(o||s!=='SA')return o||{};o={};var r=read(key('RC'))||{};for(var k in r)if(k.slice(0,3)==='SA-')o[k]=r[k];put(key('SA'),o);return o}
function load(s){var o=obj(s),r={};for(var k in o)if(k.slice(0,3)===s+'-'&&(o[k]===1||o[k]===2))r[k]=o[k];return r}
function set(id,v){var s=id.slice(0,2),o=obj(s),t=read(TK)||{};if(v){o[id]=v;t[id]=Math.floor(Date.now()/6e4)}else{delete o[id];delete t[id]}put(key(s),o);put(TK,t)}
/* 進度碼：EWDB1|題號.狀態.時間|…|總筆數（時間、筆數 36 進位）。五科一起匯出 */
function dump(){var t=read(TK)||{},a=[];ALL.forEach(function(s){var o=load(s);Object.keys(o).sort().forEach(function(i){a.push(i+'.'+o[i]+'.'+(t[i]||0).toString(B))})});
  return {code:['EWDB1'].concat(a,a.length.toString(B)).join('|'),n:a.length}}
/* 匯入是合併：同一題留時間較新的；兩邊都是沒有時間的舊紀錄而狀態不同時，留「需複習」。格式或筆數不對就整份不收 */
function restore(s){
  var p=String(s).replace(/\s+/g,'').split('|'),got=[],ch=0;
  if(p.length<2||p[0]!=='EWDB1')return {err:'這不是題庫儀表板進度碼（開頭應為 EWDB1）'};
  for(var i=1;i<p.length-1;i++){var m=/^((SS|RC|SA|SD|SM|MM)-\d{4}-\d+)\.([12])\.([0-9a-z]{1,8})$/.exec(p[i]);
    if(!m)return {err:'進度碼不完整或被改過，沒有匯入'};got.push([m[1],m[2],+m[3],parseInt(m[4],B)])}
  if(got.length!==parseInt(p[p.length-1],B))return {err:'進度碼少了一截，沒有匯入'};
  var t=read(TK)||{},O={},ok=true;
  got.forEach(function(r){var k=key(r[1]),o=O[k]||(O[k]=obj(r[1])),a=o[r[0]],ta=t[r[0]]||0;
    if(!a||r[3]>ta||(r[3]===ta&&r[2]>a)){o[r[0]]=r[2];if(r[3])t[r[0]]=r[3];ch++}});
  for(var k in O)ok=put(k,O[k])&&ok;
  if(!(put(TK,t)&&ok))return {err:'瀏覽器不讓本頁存資料，沒有匯入'};
  return {n:got.length,ch:ch};
}
return {load:load,set:set,dump:dump,restore:restore};
})();
