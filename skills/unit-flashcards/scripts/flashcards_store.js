/* 閃卡進度的唯一讀寫處：閃卡頁、混考頁、起點頁都內嵌這一份（build_flashcards.py／build_start.py 產生時嵌入，勿在頁面裡另寫一份）。
   localStorage「ew_fc_v2」＝{v:2, m:{冊:1 已遷移}, last:{冊:卡片代碼}, d:{冊:{卡片代碼:{b,d,w,g,t}}}}
   b 熟練階（0–4）、d 到期日（1970 起的本地日數）、w 忘了的次數、g 最近一次自評（1 忘了 2 猶豫 3 秒答）、t 最後自評時間（分）。
   卡片代碼由題目文字算出（study_links.card_id），中間增刪卡片不會錯位。 */
var FC=(function(){
var K='ew_fc_v2',IV=[1,3,7,14],B36=36;
function today(){var d=new Date();return Math.floor((d.getTime()-d.getTimezoneOffset()*6e4)/864e5)}
function load(){var o=null;try{o=JSON.parse(localStorage.getItem(K))}catch(e){}
  if(!o||typeof o!=='object')o={};o.v=2;['m','last','d'].forEach(function(k){if(!o[k]||typeof o[k]!=='object')o[k]={}});return o}
function put(o){try{localStorage.setItem(K,JSON.stringify(o));return true}catch(e){return false}}
/* 舊格式（鍵＝冊名，內容＝{索引:1}）→ 新格式。索引對照用改版當天的卡序 legacy；舊鍵留著不刪。舊紀錄當作答對過兩次，3 天後複習 */
function migrate(decks){
  var o=load(),n=0,ch=false,t=today();
  decks.forEach(function(k){
    if(o.m[k.k])return;
    var old=null;try{old=JSON.parse(localStorage.getItem(k.k))}catch(e){}
    if(!old||typeof old!=='object')return;
    var ids=k.old||k.ids,d=o.d[k.k]||(o.d[k.k]={});
    Object.keys(old).forEach(function(i){var id=ids[i];if(old[i]&&id&&!d[id]){d[id]={b:2,d:t+3,w:0,g:3,t:1};n++}});
    o.m[k.k]=1;ch=true;
  });
  if(ch)put(o);
  return n;
}
function get(k,id){var d=load().d[k];return d&&d[id]||null}
/* 秒答：到期（或新卡）才升一階，1→3→7→14 天；同一天重複按不會灌水。猶豫：明天。忘了：歸零、今天仍到期 */
function grade(k,id,g){
  var o=load(),d=o.d[k]||(o.d[k]={}),t=today(),r=d[id]||{b:0,d:0,w:0,g:0,t:0},due=!r.g||r.d<=t;
  if(g===1){r.b=0;r.d=t;r.w++}
  else if(g===2){if(due)r.b=Math.max(0,r.b-1);r.d=due?t+1:Math.min(r.d,t+1)}
  else if(due){r.b=Math.min(IV.length,r.b+1);r.d=t+IV[r.b-1]}
  r.g=g;r.t=Math.floor(Date.now()/6e4);d[id]=r;put(o);return r;
}
function is(r,s,t){ /* ok 已熟、due 到期、weak 弱卡（忘過、還沒回到 7 天以上間隔）、todo 還沒熟 */
  return s==='ok'?!!r&&r.g===3:s==='due'?!!r&&r.d<=t:s==='weak'?!!r&&r.w>0&&r.b<3:!r||r.g!==3}
function stat(k,ids){var d=load().d[k]||{},t=today(),s={n:ids.length,seen:0,ok:0,due:0,weak:0};
  ids.forEach(function(i){var r=d[i];if(r)s.seen++;['ok','due','weak'].forEach(function(x){if(is(r,x,t))s[x]++})});return s}
function last(k,id){var o=load();if(id===undefined)return o.last[k];if(id===null)delete o.last[k];else o.last[k]=id;put(o)}
function clear(k){var o=load();delete o.d[k];delete o.last[k];o.m[k]=1;put(o)}
/* 進度碼：EWFC2|冊:代碼.b.d.w.g.t,…|…|總筆數（數字為 36 進位）。五科共用同一份進度，所以匯出的是全部 */
function dump(){var o=load(),n=0,out=['EWFC2'];
  Object.keys(o.d).sort().forEach(function(k){var a=Object.keys(o.d[k]).map(function(i){var r=o.d[k][i];n++;
    return [i].concat([r.b,r.d,r.w,r.g,r.t].map(function(x){return (x||0).toString(B36)})).join('.')});
    if(a.length)out.push(k.replace(/^flashcards-/,'')+':'+a.join(','))});
  out.push(n.toString(B36));return {code:out.join('|'),n:n}}
/* 匯入是合併：同一張卡留最後自評的那一筆；格式或筆數不對就整份不收 */
function restore(s){
  var p=String(s).replace(/\s+/g,'').split('|'),n=0,got=[],t=today();
  if(p.length<2||p[0]!=='EWFC2')return {err:'這不是閃卡進度碼（開頭應為 EWFC2）'};
  var total=parseInt(p[p.length-1],B36);
  for(var i=1;i<p.length-1;i++){
    var m=/^([A-Za-z0-9-]+):(.+)$/.exec(p[i]);if(!m)return {err:'進度碼不完整或被改過，沒有匯入'};
    var c=m[2].split(',');
    for(var j=0;j<c.length;j++){
      if(!/^[0-9a-z]{4,16}(\.[0-9a-z]{1,8}){5}$/.test(c[j]))return {err:'進度碼不完整或被改過，沒有匯入'};
      var f=c[j].split('.'),v=f.slice(1).map(function(x){return parseInt(x,B36)});
      if(v[0]>4||v[3]<1||v[3]>3)return {err:'進度碼不完整或被改過，沒有匯入'};
      got.push(['flashcards-'+m[1],f[0],{b:v[0],d:Math.min(v[1],t+14),w:v[2],g:v[3],t:v[4]}]);n++;
    }
  }
  if(n!==total)return {err:'進度碼少了一截（應有 '+(total||0)+' 筆，只讀到 '+n+' 筆），沒有匯入'};
  var o=load(),ch=0;
  got.forEach(function(x){var d=o.d[x[0]]||(o.d[x[0]]={}),r=d[x[1]];
    if(!r||x[2].t>r.t){if(r)x[2].w=Math.max(r.w,x[2].w);d[x[1]]=x[2];ch++}});
  if(!put(o))return {err:'瀏覽器不讓本頁存資料，沒有匯入'};
  return {n:n,ch:ch};
}
return {migrate:migrate,get:get,grade:grade,is:is,stat:stat,last:last,clear:clear,dump:dump,restore:restore,today:today};
})();
