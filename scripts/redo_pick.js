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
