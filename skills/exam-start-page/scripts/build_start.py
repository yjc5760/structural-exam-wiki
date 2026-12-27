#!/usr/bin/env python3
"""exam-wiki 五科共用「從這裡開始」起點頁產生器。

用法：python scripts/build_start.py --repo <科目資料夾，如 SS> [--out start.html]

資料來源（皆在 repo 內，不寫死在程式）：
  study/data/start-links.json   各單元連結（parse_links.py 從清單合併）
  raw/json/syllabus_taxonomy.json  科目／單元名稱
  raw/json/question_index.json     題數（全科、各單元）
樣式：科目資料夾 scripts/start.css（若有）→ 與本檔同目錄的 start.css → skill 的 assets/start.css。
任何欄位為空就不輸出那一列，所以教材還沒做齊的科目也能先產生。
"""
import argparse, json, re, sys
from collections import Counter
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import study_links


def a(href, text, cls="", ext=None):
    if ext is None:
        ext = href.startswith("http")
    tgt = ' target="_blank" rel="noopener"' if ext else ""
    c = f' class="{cls}"' if cls else ""
    return f'<a href="{escape(href)}"{c}{tgt}>{text}</a>'


def li(href, text):
    return f"<li>{a(href, text)}</li>" if href else ""


def inline_links(pairs, sep=" ・ "):
    return sep.join(a(h, escape(t)) for t, h in pairs)


class Site:
    def __init__(self, repo: Path):
        self.repo = repo
        self.cfg = json.loads((repo / "study/data/start-links.json").read_text(encoding="utf-8"))
        self.subj = self.cfg["subject"]
        tax = json.loads((repo / "raw/json/syllabus_taxonomy.json").read_text(encoding="utf-8"))
        s = next(x for x in tax["subjects"] if x["id"] == self.subj)
        self.subj_name = self.cfg.get("subject_name") or s["name"]
        self.item_names = {i["id"]: i["name"] for u in s["units"] for i in u["items"]}
        qs = json.loads((repo / "raw/json/question_index.json").read_text(encoding="utf-8"))["questions"]
        self.n_q = len(qs)
        self.per_unit = Counter(q.get("primaryTopicId") for q in qs)
        self.primary = {}
        for q in qs:
            self.primary.setdefault(q.get("primaryTopicId"), []).append(q["moduleId"])
        self.units = self.cfg["units"]
        for u in self.units:
            u.setdefault("name", self.item_names.get(u["id"], u["id"]))
            for k in ("textbook", "textbook_videos", "flashcards", "solutions", "practice"):
                u.setdefault(k, [])
        self.g = self.cfg["global"]
        self.missing = []
        self.tb = study_links.textbook_meta(repo)   # 教科書各冊的章名與「蓋住重推」代碼（2026-12-27 起）
        self.um = study_links.unit_meta(repo)       # 單元總覽的必背公式代碼與近 6 考年題（2026-12-27 起）
        self.lec = study_links.lecture_meta(repo)   # 講義的自我檢測代碼與精選題（2026-12-27 起）

    # ---------- 檢查相對連結是否存在 ----------
    def check(self, href):
        if href and not href.startswith("http") and not href.startswith("#"):
            if not (self.repo / href).exists():
                self.missing.append(href)
        return href

    def practice(self, qid):
        """練習卷 PDF（考卷原題＋作答紙）連結；沒有就空字串（2026-12-25 起）"""
        f = study_links.practice_pdf(self.repo, qid)
        return f' {a("study/" + f, "🖨️ 練習卷", "pr", ext=True)}' if f else ""

    @staticmethod
    def mark(qid):
        """打卡按鈕，文字由頁尾 JS 填（RP.label）；沒有 JS 就不顯示"""
        return f'<button type="button" class="xq" data-q="{escape(qid)}"></button>'

    def lecture_line(self, u):
        """觀念講義＋考前急救版；.lcp 由頁尾 JS 依瀏覽器紀錄填「上次讀到／自測／精選題」"""
        h = u.get("lecture", "")
        if not h:
            return ""
        if u["id"] not in self.lec:
            return li(h, "觀念講義（網頁）")
        return (f"<li>{a(h, '觀念講義（網頁）')} ・ {a(h + '#quick', '⚡ 考前急救版')}"
                f'<small class="lcp" data-u="{u["id"]}"></small></li>')

    def textbook_line(self, t, h):
        """教科書一冊＋兩個考前視圖；.tbp 由頁尾 JS 依瀏覽器紀錄填「上次讀到／已讀／重推」"""
        x, b = a(h, "教科書" if t == "教科書" else "教科書：" + escape(t)), Path(h).stem[9:]
        if b not in self.tb:
            return f"<li>{x}</li>"
        return (f"<li>{x} ・ {a(h + '#cards', '🧩 重建卡')} ・ {a(h + '#dojo', '🙈 重推')}"
                f'<small class="tbp" data-b="{escape(b)}"></small></li>')

    def unit_block(self, i, u):
        c = self.check
        for k in ("overview", "lecture"):
            c(u.get(k, ""))
        vh = u.get("video_handout", "")
        if isinstance(vh, list):      # 分集影片講義 [[標題, 網址], ...]
            for _, h in vh:
                c(h)
            vh_line = (f"<li>{a(vh[0][1], '影片講義（圖文）')}</li>" if len(vh) == 1 else
                       f"<li>影片講義（圖文，{len(vh)} 集）：{inline_links(vh)}</li>")
        else:
            c(vh)
            vh_line = li(vh, '影片講義（圖文）')
        tb = "".join(self.textbook_line(t, c(h)) for t, h in u["textbook"])
        fc = u["flashcards"]
        for _, h in fc:
            c(h)
        # 每冊後面的 .fcp 由頁尾的 JS 依瀏覽器紀錄填「已熟／到期」（2026-12-27 起）
        fcp = lambda h: f' <small class="fcp" data-d="{escape(Path(h).stem)}"></small>'  # noqa: E731
        fc_line = ("" if not fc else
                   f"<li>{a(fc[0][1], '閃卡：必記重點自我測驗')}{fcp(fc[0][1])}</li>" if len(fc) == 1 else
                   f"<li>閃卡（必記重點自我測驗）：{' ・ '.join(a(h, escape(t)) + fcp(h) for t, h in fc)}</li>")
        tv = [list(x) for x in u["textbook_videos"]]
        heads = {t.split(" ", 1)[0] for t, _ in tv if " " in t}
        if len(tv) > 1 and len(heads) == 1 and all(" " in t for t, _ in tv):
            tv = [[t.split(" ", 1)[1], h] for t, h in tv]   # 去掉各集共同前綴（如「塑性分析」）
        tbv = f"<li>教科書講解影片：{inline_links(tv)}</li>" if tv else ""
        lv, la = u.get("lecture_video"), u.get("lecture_anim")
        if isinstance(lv, list) or isinstance(la, list):   # 分集影片 [[標題, 網址], ...]
            vid_line = ""
            for name, v in (("觀念講義影片", lv), ("觀念講義影片（動畫版）", la)):
                if isinstance(v, list):
                    vid_line += f"<li>{name[:-1]}，{len(v)} 集）：{inline_links(v)}</li>" if name.endswith("）") \
                        else f"<li>{name}（{len(v)} 集）：{inline_links(v)}</li>"
                elif v:
                    vid_line += f"<li>{a(v, name)}</li>"
        else:
            vids = [(t, u.get(k)) for t, k in (("觀念講義影片", "lecture_video"), ("動畫版", "lecture_anim")) if u.get(k)]
            if len(vids) == 1 and vids[0][0] == "動畫版":
                vids = [("觀念講義影片（動畫版）", vids[0][1])]
            vid_line = f"<li>{inline_links(vids)}</li>" if vids else ""
        sols = ""
        if u["solutions"]:
            sols = "".join(f'<li>{a(h, f"<span class=qid>{escape(q)}</span> {escape(t)}")}{self.practice(q)}{self.mark(q)}</li>'
                           for q, t, h in u["solutions"])
        if u["practice"]:   # 有影片的題目不重列；兩者並存時只補沒有影片的精選題
            has = {x[0] for x in u["solutions"]}
            sols += "".join(f'<li>{a(c(h), f"<span class=qid>{escape(q)}</span> {escape(t)}（解析頁）")}{self.practice(q)}{self.mark(q)}</li>'
                           for q, t, h in u["practice"] if q not in has)
        if u["solutions"] or u["practice"]:   # 沒有影片／精選題的練習卷另列，避免找不到
            shown = {x[0] for x in u["solutions"] + u["practice"]}
            rest = [q for q in self.primary.get(u["id"], []) if q not in shown and study_links.practice_pdf(self.repo, q)]
            sols += "".join(f'<li><span class=qid>{escape(q)}</span>{self.practice(q)}{self.mark(q)}</li>' for q in rest)
        nvid, nq = len(u["solutions"]), self.per_unit.get(u["id"], 0)
        bits = [f"歷屆 {nq} 題"] if nq else []
        if nvid:
            bits.append(f"{nvid} 支解題影片")
        elif u["practice"]:
            bits.append(f"{len(u['practice'])} 題精選")
        practice_block = (f"""
    <div class="col wide">
      <h4><span class="dot d6"></span>試一題 → <span class="dot d4"></span>練題目 <small>讀完講義先任選一題試寫；之後每題都先自己寫，寫過才看解答</small></h4>
      <ul class="sols">{sols}</ul>
    </div>""" if sols else "")
        overview = u.get("overview", "")
        return f"""
<details class="unit" id="{u['id']}"{' open' if i == 0 else ''}>
  <summary>
    <span class="unum">{i+1}</span>
    <span class="utitle"><span class="uid">{u['id']}</span>{escape(u['name'])}</span>
    <span class="ucount">{' ・ '.join(bits)}</span>
  </summary>
  <div class="ubody">
    <div class="col">
      <h4><span class="dot d1"></span>先看（15 分鐘）</h4>
      <ul>{self.overview_line(u)}</ul>
      <h4><span class="dot d2"></span>懂原理 <small>文字或影片選一種</small></h4>
      <ul>
        {self.lecture_line(u)}
        {vid_line}
        {vh_line}
        {li(u.get('slides_pdf', ''), '講義簡報 PDF')}
        {tb}
        {tbv}
      </ul>
    </div>
    <div class="col">
      <h4><span class="dot d3"></span>記公式</h4>
      <ul>
        {li(u.get('formula_video', ''), '公式記憶影片')}
        {li(overview, '單元總覽的「必須自己背」清單')}
        {fc_line}
      </ul>
      <h4><span class="dot d5"></span>問到懂</h4>
      <ul>
        {li(u.get('notebooklm', ''), 'NotebookLM 單元筆記本') or '<li>把單元總覽與觀念講義丟給 AI 提問</li>'}
      </ul>
    </div>{practice_block}
  </div>
</details>"""

    # ---------- 進度表 ----------
    def plan(self, weeks):
        """回傳 [(起週, 迄週, 單元們)]。第 1 週定方向、最後至少 1 週總複習。
        單元數 ≤ 可用週數：每單元 1 週；12 週版多出的週數依歷屆題數分給大單元（weeks12 可逐單元指定）。
        單元數 > 可用週數：連續單元合併同一週。"""
        avail = weeks - 2
        n = len(self.units)
        if n == 0:
            return []
        if n > avail:
            base, rem = divmod(n, avail)
            groups, k = [], 0
            for j in range(avail):
                sz = base + (1 if j < rem else 0)
                groups.append(self.units[k:k + sz]); k += sz
            return [(2 + j, 2 + j, grp) for j, grp in enumerate(groups)]
        # weeks12：該單元在 12 週版的指定週數；沒指定的單元先排 1 週，
        # 多出的週數依歷屆題數由多到少每單元加 1 週（最後至少留 1 週總複習）。
        alloc = [u.get("weeks12", 1) if weeks >= 12 else 1 for u in self.units]
        if weeks >= 12:
            free = [k for k, u in enumerate(self.units) if "weeks12" not in u]
            free.sort(key=lambda k: -self.per_unit.get(self.units[k]["id"], 0))
            extra = max(0, avail - sum(alloc))
            for k in free[:extra]:
                alloc[k] += 1
        out, w = [], 2
        for u, d in zip(self.units, alloc):
            out.append((w, w + d - 1, [u]))
            w += d
        assert w <= weeks, f"{weeks} 週進度表排不下"
        return out

    def schedule_rows(self, weeks):
        def lab(s, e):
            return f"第 {s} 週" if s == e else f"第 {s}–{e} 週"
        rows = [("第 1 週", "定方向", "看出題頻率熱圖與讀書策略影片，排定自己的單元順序；開始 " + self.units[0]["id"])]
        last = 1
        for s, e, grp in self.plan(weeks):
            name = "、".join(f"{u['id']} {u['name']}" for u in grp)
            if len(grp) > 1:
                what = "每單元：單元總覽 → 觀念講義 → 試寫一題 → 背公式 → 練 2 題以上"
            elif e > s:
                what = "第一週：單元總覽、觀念講義、試寫一題、背公式；之後：清單上的考古題全部自己寫一遍"
            else:
                what = "單元總覽 → 觀念講義 → 試寫一題 → 公式影片 → 練 3 題以上"
            rows.append((lab(s, e), name, what))
            last = e
        rows.append((lab(last + 1, weeks), "總複習", "重看各單元總覽的「必背公式」，限時重寫錯過的題目，用 AI 改卷找出還沒補起來的盲點"))
        return "".join(f"<tr><td>{escape(x)}</td><td>{escape(y)}</td><td>{escape(z)}</td></tr>" for x, y, z in rows)

    # ---------- 閃卡進度 ----------
    def flashcards(self):
        """回傳 (單元區上方的混考入口, 頁尾 JS)。進度讀寫共用 flashcards_store.js；沒有閃卡就兩個空字串"""
        decks = study_links.flashcard_decks(self.repo)
        store = next((p for p in (HERE / "flashcards_store.js", HERE.parent / "assets/flashcards_store.js") if p.exists()), None)
        if not decks or not store:
            return "", ""
        href = self.check(f"study/flashcards-{self.subj}-review.html")
        n = sum(len(d["ids"]) for d in decks)
        tip = (f'\n  <div class="tip" style="margin-bottom:12px"><b>閃卡複習</b>　<span id="fcsum">全科 {len(decks)} 冊 {n} 張</span>　'
               f'{a(href, "🔀 全科混考衝刺")}</div>')
        js = ("<script>\n" + store.read_text(encoding="utf-8").strip() + "\n(function(){\nvar D=" + study_links.js(decks) + ",HREF=" + study_links.js(href) + r""";
function draw(){
  FC.migrate(D);var S={},n=0,ok=0,due=0,seen=0;
  D.forEach(function(d){var x=S[d.k]=FC.stat(d.k,d.ids);n+=x.n;ok+=x.ok;due+=x.due;seen+=x.seen});
  document.querySelectorAll('.fcp').forEach(function(e){var x=S[e.getAttribute('data-d')];if(!x)return;
    e.textContent=x.seen?'已熟 '+x.ok+'/'+x.n+(x.due?'｜到期 '+x.due:''):x.n+' 張'});
  var b=document.getElementById('fcsum');b.textContent='全科 '+D.length+' 冊 '+n+' 張'+(seen?'，已熟 '+ok+' 張':'')+(due?'，':'');
  if(due){var l=document.createElement('a');l.href=HREF+'#due';l.textContent='今天到期 '+due+' 張';b.appendChild(l)}
}
draw();addEventListener('pageshow',draw);addEventListener('storage',draw);
})();
</script>
""")
        return tip, js

    # ---------- 講義進度 ----------
    def lectures(self):
        """回傳 (單元區上方的作戰摘要, 頁尾 JS)。進度讀寫共用 lecture_store.js；沒有講義就兩個空字串"""
        store = next((p for p in (HERE / "lecture_store.js", HERE.parent / "assets/lecture_store.js") if p.exists()), None)
        M = {u["id"]: self.lec[u["id"]] for u in self.units if u["id"] in self.lec}
        if not M or not store:
            return "", ""
        n = len({q for m in M.values() for q in m["x"]})
        tip = (f'\n  <div class="tip" style="margin-bottom:12px"><b>講義與精選題</b>　<span id="lcsum">{len(M)} 份講義，精選 {n} 題。'
               "在講義裡打卡後，這裡會列出還沒寫和卡關的題</span></div>")
        js = ("<script>\n" + store.read_text(encoding="utf-8").strip() + "\n" + self.store_js("redo_pick.js") + "\n(function(){\nvar M=" + study_links.js(M) + r""";
function draw(){
  var X={},tot=0,ok=0,bad=0,any=false,next='';
  Object.keys(M).forEach(function(u){var m=M[u],s=LC.stat(u,m.q,m.x),t=[];
    if(s.pos)t.push('上次讀到「'+(m.n[s.pos.s]||'')+'」');
    if(s.qok+s.qbad)t.push('自測 '+s.qok+'/'+s.qn+(s.qbad?'，卡住 '+s.qbad:''));
    if(s.xok+s.xbad)t.push('精選題寫對 '+s.xok+'/'+s.xn+(s.xbad?'，卡關 '+s.xbad:''));
    if(t.length)any=true;m.x.forEach(function(q){X[q]=LC.x(q)});
    var e=document.querySelector('.lcp[data-u="'+u+'"]');if(e)e.textContent=t.length?'　'+t.join('｜'):''});
  Object.keys(X).forEach(function(q){tot++;if(X[q]===2)ok++;if(X[q]===1)bad++});
  document.querySelectorAll('.xq').forEach(function(e){var q=e.getAttribute('data-q');e.textContent=RP.label(q,['⬜ 打卡','⚠️ 卡關','✅ 寫對']);
    e.setAttribute('data-g',LC.x(q));e.setAttribute('aria-label',q+' '+e.textContent.replace(/^\S+\s*/,'')+'，按一下打卡')});
  if(any)document.getElementById('lcsum').textContent='精選 '+tot+' 題：寫對 '+ok+'、卡關待重練 '+bad+'、未寫 '+(tot-ok-bad);
}
draw();addEventListener('pageshow',draw);addEventListener('storage',draw);
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.xq');if(b)RP.open(b,b.getAttribute('data-q'),function(){dispatchEvent(new Event('storage'))})});
})();
</script>
""")
        return tip, js

    # ---------- 今天該重寫的題目（2026-12-27 起） ----------
    def redo(self):
        """回傳 (區塊, 頁尾 JS)。排程規則在 lecture_store.js（LC.plan／LC.redo），這裡只負責列出；要接在 lectures() 的 JS 後面"""
        Q = {}
        for uid, ids in self.primary.items():
            u = next((x for x in self.units if x["id"] == uid), {})
            for q in ids:
                pv = f"study/problems-view/{q}.html"
                Q[q] = [uid, study_links.practice_pdf(self.repo, q), 1 if (self.repo / pv).exists() else 0]
        U = {uid: [self.item_names.get(uid, uid)] for uid in self.primary}
        for u in self.units:
            if u["id"] in U:
                U[u["id"]] += [u.get("lecture", ""), u.get("overview", ""), u["flashcards"][0][1] if u["flashcards"] else ""]
        sec = """
<section id="redo">
  <h2>今天該重寫的題目</h2>
  <p class="sub">寫錯的題選好原因，3 天後排回這裡重寫；寫對了，隔 14 天再確認一次就過關。</p>
  <div id="rdbox"><p class="tip">這份清單需要瀏覽器的 JavaScript。</p></div>
  <p id="rdmsg" role="status"></p>
</section>
"""
        js = ("<script>\n(function(){\nvar S=" + study_links.js(self.subj) + ",Q=" + study_links.js(Q) + ",U=" + study_links.js(U) + r""";
var box=document.getElementById('rdbox'),msg=document.getElementById('rdmsg'),all=false,TOP=5;
function h(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function a(u,t){return '<a href="'+h(u)+'" target="_blank">'+t+'</a>'}
/* 依寫錯原因給一個重寫前的動作；單元沒有那種教材就往下找 */
function tip(r,u,q){var lec=u[1]||u[2],ov=u[2]||u[1],fc=u[3]||ov;
  return r===1?(lec?'重寫前先讀 '+a(lec,u[1]?'觀念講義':'單元總覽'):''):r===2?(fc?'重寫前先背 '+a(fc,u[3]?'閃卡':'單元總覽的必背公式'):''):
    r===3?'這次每一步都寫出單位，算完代回檢查':r===4?'這次計時 25 分鐘，寫不完就停筆':r===5?'動筆前先圈出題目給的條件和要求的答案':''}
function row(p){var q=Q[p.id],u=U[q[0]],pv='study/problems-view/'+p.id+'.html',t=tip(p.r,u,q);
  return '<li><div class="rdm"><b class="qid">'+p.id+'</b> <span>'+h(u[0])+'</span><small>'+(p.g===2?'✅ 上次寫對，再確認一次':'⚠️ '+LC.WHY[p.r])+'｜寫錯過 '+p.w+' 次｜'+(p.left<0?'已過 '+-p.left+' 天':'今天到期')+'</small>'+
    (t?'<small>'+t+'</small>':'')+'</div><div class="rda">'+(q[1]?a('study/'+q[1],'🖨️ 練習卷'):q[2]?a(pv,'📄 看題目（解析在下方，先別捲）'):'')+(q[1]&&q[2]?a(pv,'📄 寫完看解析'):'')+
    '<button type="button" class="btn primary" data-q="'+p.id+'">寫完打卡</button></div></li>'}
function draw(){
  var L=LC.redo(S).filter(function(p){return Q[p.id]}),due=L.filter(function(p){return p.left<=0}),next=L.filter(function(p){return p.left>0}),H='',o={},W={},any=0;
  if(due.length){H='<ul class="rd">'+(all?due:due.slice(0,TOP)).map(row).join('')+'</ul>';
    if(due.length>TOP)H+='<p><button type="button" class="btn ghost" id="rdall">'+(all?'只看前 '+TOP+' 題':'還有 '+(due.length-TOP)+' 題到期，全部列出')+'</button></p>'}
  else H='<p class="tip">'+(next.length?'今天沒有要重寫的題目。下一題是 '+RP.date(next[0].d)+' 的 '+next[0].id+'。':
    '目前沒有排定重寫的題目。寫完考題後，在<a href="#units">下方解題清單</a>、觀念講義、單元總覽或出題頻率熱圖按「打卡」；寫錯的題會自動排進來。')+'</p>';
  if(next.length)H+='<details><summary>之後排定的 '+next.length+' 題</summary><ul>'+next.map(function(p){return '<li>'+RP.date(p.d)+'　'+(Q[p.id][2]?a('study/problems-view/'+p.id+'.html',p.id):p.id)+' '+h(U[Q[p.id][0]][0])+'（'+(p.g===2?'再確認一次':LC.WHY[p.r])+'）</li>'}).join('')+'</ul></details>';
  Object.keys(Q).forEach(function(i){var p=LC.plan(i);if(p&&p.r){W[p.r]=(W[p.r]||0)+1;any++}});
  if(any)H+='<p class="rds">寫錯原因統計：'+Object.keys(W).sort(function(x,y){return W[y]-W[x]}).map(function(k){return LC.WHY[k]+' '+W[k]+' 題'}).join('、')+'</p>';
  LC.redo().forEach(function(p){var s=p.id.slice(0,2);if(s!==S&&p.left<=0)o[s]=(o[s]||0)+1});
  if(Object.keys(o).length)H+='<p class="rds">其他科今天：'+Object.keys(o).sort().map(function(s){return '<a href="../'+s+'/start.html#redo">'+s+' '+o[s]+' 題</a>'}).join('、')+'</p>';
  if(box._h!==H){box._h=H;box.innerHTML=H}
}
function again(){dispatchEvent(new Event('storage'))}
box.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
  if(b.id==='rdall'){all=!all;draw();return}
  var q=b.getAttribute('data-q'),old=LC.raw(q);
  RP.open(b,q,function(){again();var p=LC.plan(q);
    msg.textContent=q+(!LC.x(q)?' 的紀錄已清除。':p&&p.d?' 已記錄，'+RP.date(p.d)+' 再寫一次。':' 過關了，不再排重寫。');
    var u=document.createElement('button');u.type='button';u.className='xq';u.textContent='復原';u.onclick=function(e){e.stopPropagation();LC.raw(q,old);msg.textContent='已復原 '+q+'。';again()};msg.appendChild(u);u.focus()})});
draw();addEventListener('pageshow',draw);addEventListener('storage',draw);addEventListener('focus',draw);
})();
</script>
""")
        return sec, js

    # ---------- 單元總覽進度與全部進度的備份 ----------
    def store_js(self, name):
        p = next((p for p in (HERE / name, HERE.parent / "assets" / name) if p.exists()), None)
        return p.read_text(encoding="utf-8").strip() if p else ""

    def overviews(self):
        """回傳 (進度備份區, 頁尾 JS)。公式默寫讀 unit_store.js、考題打卡讀 lecture_store.js；沒有單元總覽就兩個空字串"""
        M, store = self.um, self.store_js("unit_store.js")
        if not M or not store:
            return "", ""
        box = """
  <details class="tip" id="backup" style="margin-top:14px"><summary><b>💾 進度備份／換裝置</b>（閃卡、考題打卡與錯題、講義、教科書、單元總覽、題庫儀表板一次帶走，五科一起）</summary>
    <p>進度只存在這個瀏覽器。換裝置或清除瀏覽資料前，按「複製全部進度碼」存起來；到新裝置的這一頁貼上再按「匯入」。匯入是合併，同一項留較新的紀錄。各頁自己匯出的進度碼也可以貼在這裡。</p>
    <textarea id="bkcode" rows="4" style="width:100%" aria-label="進度碼" placeholder="把進度碼貼在這裡，再按「匯入」"></textarea>
    <p><button type="button" id="bkout">複製全部進度碼</button> <button type="button" id="bkfile">下載成檔案</button> <button type="button" id="bkin">匯入</button> <span id="bkmsg" role="status"></span></p>
  </details>"""
        js = ("<script>\n" + store + "\n" + self.store_js("dash_store.js") + "\n(function(){\nvar M=" + study_links.js(M) + r""";
function draw(){document.querySelectorAll('.unp').forEach(function(e){
  var m=M[e.getAttribute('data-u')];if(!m)return;var a=UN.stat(e.getAttribute('data-u'),m.f),t=[],x=typeof LC==='undefined'?null:LC.stat('',[],m.x);
  if(a.ok+a.bad)t.push('必背熟練 '+a.ok+'/'+a.n+(a.bad?'，待重背 '+a.bad:''));
  if(x&&x.xok+x.xbad)t.push((m.r?'近 6 年':'主考點')+'寫對 '+x.xok+'/'+x.xn+' 題'+(x.xbad?'，卡關 '+x.xbad:''));
  e.textContent=t.length?'　'+t.join('｜'):''})}
draw();addEventListener('pageshow',draw);addEventListener('storage',draw);
/* 總進度碼：EWALL1~份數~各頁的進度碼… 每一份由自己的 store 檢查 */
var S={EWFC2:['閃卡',window.FC],EWLC1:['講義與考題打卡',window.LC],EWTB1:['教科書',window.TB],EWUN1:['公式默寫',window.UN],EWDB1:['題庫儀表板',window.DB]},$=function(i){return document.getElementById(i)};
function msg(t){$('bkmsg').textContent=t}
function all(){var a=[],n=0;Object.keys(S).forEach(function(k){if(!S[k][1])return;var d=S[k][1].dump();if(d.n){a.push(d.code);n+=d.n}});
  return n?{code:['EWALL1',a.length].concat(a).join('~'),n:n}:null}
$('bkout').onclick=function(){var d=all();if(!d){msg('還沒有進度可以匯出');return}var t=$('bkcode');t.value=d.code;t.select();
  var no=function(){msg('已選取，請按 Ctrl＋C 或長按複製')};
  navigator.clipboard&&isSecureContext?navigator.clipboard.writeText(d.code).then(function(){msg('已複製（'+d.n+' 筆）')},no):no()};
$('bkfile').onclick=function(){var d=all();if(!d){msg('還沒有進度可以匯出');return}var a=document.createElement('a'),t=new Date();a.href=URL.createObjectURL(new Blob([d.code],{type:'text/plain'}));
  a.download='備考進度-'+t.getFullYear()+('0'+(t.getMonth()+1)).slice(-2)+('0'+t.getDate()).slice(-2)+'.txt';a.click();setTimeout(function(){URL.revokeObjectURL(a.href)},2000);msg('已下載（'+d.n+' 筆）')};
$('bkin').onclick=function(){var p=$('bkcode').value.replace(/\s+/g,'').split('~'),want=null,out=[];
  if(p[0]==='EWALL1'){want=+p[1];p=p.slice(2)}
  if(!p[0]){msg('請先貼上進度碼');return}
  if(want!==null&&p.length!==want){msg('進度碼少了一截（應有 '+want+' 份，只讀到 '+p.length+' 份），沒有匯入');return}
  p.forEach(function(c){var s=S[c.split('|')[0]];if(!s||!s[1]){out.push('有一份看不懂，略過');return}
    var r=s[1].restore(c);out.push(s[0]+'：'+(r.err||'讀到 '+r.n+' 筆，更新 '+r.ch+' 筆'))});
  msg(out.join('；'));dispatchEvent(new Event('storage'))};
if(location.hash==='#backup'){$('backup').open=true;$('backup').scrollIntoView()}
})();
</script>
""")
        return box, js

    def overview_line(self, u):
        h = u.get("overview", "")
        if not h:
            return "<li>單元總覽製作中</li>"
        x = a(h, "單元總覽：考什麼、哪些公式要背")
        if u["id"] not in self.um:
            return f"<li>{x}</li>"
        return f"<li>{x} ・ {a(h + '#sprint', '⚡ 只剩三天')}<small class=\"unp\" data-u=\"{u['id']}\"></small></li>"

    # ---------- 教科書進度 ----------
    def textbooks(self):
        """頁尾 JS；進度讀寫共用 textbook_store.js。沒有教科書就空字串"""
        store = next((p for p in (HERE / "textbook_store.js", HERE.parent / "assets/textbook_store.js") if p.exists()), None)
        if not self.tb or not store:
            return ""
        return ("<script>\n" + store.read_text(encoding="utf-8").strip() + "\n(function(){\nvar M=" + study_links.js(self.tb) + r""";
function draw(){document.querySelectorAll('.tbp').forEach(function(e){
  var b=e.getAttribute('data-b'),m=M[b];if(!m)return;var s=TB.stat(b,Object.keys(m.n),m.q),t=[];
  if(s.pos&&m.n[s.pos.c])t.push('上次讀到「'+m.n[s.pos.c]+'」');
  if(s.cok)t.push('已讀 '+s.cok+'/'+s.cn+' 章');
  if(s.qok+s.qbad)t.push('重推過關 '+s.qok+'/'+s.qn+(s.qbad?'，卡住 '+s.qbad:''));
  e.textContent=t.length?'　'+t.join('｜'):''})}
draw();addEventListener('pageshow',draw);addEventListener('storage',draw);
})();
</script>
""")

    # ---------- 整頁 ----------
    def build(self):
        g, S, N = self.g, self.subj, self.subj_name
        site = self.cfg["site"]
        # 樣式：科目資料夾 scripts/start.css（自訂）→ 與本檔同目錄（根目錄 scripts/）→ skill 的 assets/
        cands = [self.repo / "scripts/start.css", HERE / "start.css", HERE.parent / "assets/start.css"]
        css = next(c for c in cands if c.exists()).read_text(encoding="utf-8")
        units_html = "".join(self.unit_block(i, u) for i, u in enumerate(self.units))
        n_vid = sum(len(u["solutions"]) for u in self.units)
        n_tb = sum(len(u["textbook"]) for u in self.units)
        n_nb = sum(1 for u in self.units if u.get("notebooklm"))
        n_fc = sum(len(u["flashcards"]) for u in self.units)
        stats = [(len(self.units), "個重點單元"), (self.n_q, "題歷屆考題")]
        if n_tb:
            stats.append((n_tb, "冊教科書"))
        if n_fc:
            stats.append((n_fc, "組閃卡"))
        if n_vid:
            stats.append((n_vid, "支解題影片"))
        if n_nb:
            stats.append((n_nb, "本 NotebookLM 筆記本"))
        stats_html = "".join(f"<div><b>{v}</b>{t}</div>" for v, t in stats)
        wiki = g.get("wiki", "index.html")
        feedback = g.get("feedback", "")
        freq = self.check(g.get("frequency", ""))
        cta = a(freq, "第一步：看出題頻率熱圖", "btn primary") if freq else a(wiki, "進入題庫儀表板", "btn primary", ext=False)
        if g.get("strategy_video"):
            cta += a(g["strategy_video"], "▶ 全科讀書策略影片", "btn ghost")
        topics = g.get("topic_videos", [])
        topic_html = (f"""
  <div class="tip"><b>跨單元主題影片</b>　{inline_links(topics)}</div>""" if topics else "")
        fc_tip, fc_js = self.flashcards()
        lc_tip, lc_js = self.lectures()
        rd_sec, rd_js = self.redo() if lc_js else ("", "")
        bk_box, bk_js = self.overviews()
        fb = a(feedback, "回報") if feedback else "回報"
        gc = g.get("goatcounter", "")
        gc_html = (f'<script data-goatcounter="https://{escape(gc)}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'
                   if gc else "<!-- 流量統計：在 start-links.json 的 global.goatcounter 填 GoatCounter 代碼即啟用 -->")
        return f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(N)} 從這裡開始</title>
<meta name="description" content="結構技師「{escape(N)}」考古題知識庫的學習路徑：出題頻率、單元總覽、觀念講義、教科書、公式記憶、解題影片與 AI 協作，一頁看懂怎麼讀。">
<meta property="og:title" content="{escape(N)}（{S}）從這裡開始">
<meta property="og:description" content="把歷屆考古題變成知識庫：客製化講義與教科書、列印考題限時練、AI 改卷找盲點，免費使用。">
<meta property="og:url" content="{escape(site)}start.html">
<meta property="og:type" content="website">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&family=Noto+Serif+TC:wght@700;900&display=swap" rel="stylesheet">
<style>
{css}
.feats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}}
.feat{{background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:14px 16px;font-size:15px}}
.feat b{{display:block;font-size:16px;margin-bottom:2px}}
.feat p{{margin:0;color:var(--muted);font-size:14px;line-height:1.6}}
.fcp{{color:var(--muted);white-space:nowrap}}
.xq{{font:500 12px/1.5 inherit;font-family:inherit;cursor:pointer;margin-left:6px;padding:1px 8px;border:1px solid var(--line);border-radius:12px;background:none;color:var(--muted);white-space:nowrap}}
.xq:empty{{display:none}}.xq:hover,.xq[data-g="1"]{{color:var(--accent);border-color:var(--accent)}}
#redo{{padding-top:0}}#redo .sub{{margin-bottom:14px}}#redo summary{{cursor:pointer}}
.rd{{list-style:none;padding:0;margin:0 0 12px}}
.rd li{{display:flex;flex-wrap:wrap;align-items:center;gap:8px 18px;background:var(--paper);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:8px;padding:12px 16px;margin-bottom:8px}}
.rdm{{flex:1 1 300px}}.rdm small{{display:block;color:var(--muted);font-size:14px}}
.rda{{display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px;font-size:15px}}
.rda .btn,#rdall{{font-family:inherit;cursor:pointer;padding:7px 14px;font-size:14px}}#rdall{{background:none}}
.rds,#rdmsg{{color:var(--muted);font-size:15px;margin:8px 0 0}}
.lcp,.tbp,.unp{{color:var(--muted)}}
</style>
</head>
<body>
<header class="top"><div class="wrap">
  <b>exam-wiki-{S}</b>
  <nav>{a('#redo','今天重寫',ext=False) if rd_sec else ''}{a('#path','路徑',ext=False)}{a('#units','單元',ext=False)}{a('#plan','進度表',ext=False)}{a(wiki,'題庫儀表板',ext=False)}</nav>
</div></header>

<main class="wrap">
<div class="hero">
  <div class="kicker">結構技師 ・ {escape(N)}（{S}）</div>
  <h1>從這裡開始</h1>
  <p class="lead">這是用歷屆考古題集成的知識庫：從題目長出單元總覽、觀念講義和教科書，列印考題限時寫，再讓 AI 幫你改卷、找出學習盲點。照著下面六步走，不用一次把所有連結點完。</p>
  <div class="cta">{cta}</div>
  <div class="stats">{stats_html}</div>
</div>
{rd_sec}
<section id="what">
  <h2>這個知識庫能做什麼</h2>
  <p class="sub">所有教材都從考古題出發，考什麼就讀什麼。</p>
  <div class="feats">
    <div class="feat"><b>考古題知識庫</b><p>歷屆 {self.n_q} 題逐題解析，依命題大綱分類，可依單元、年份、考點篩選。{a(wiki,'開啟題庫',ext=False)}</p></div>
    <div class="feat"><b>客製化講義與教科書</b><p>每個單元都有單元總覽、觀念講義；重點單元另有從第一性原理推導公式的教科書。</p></div>
    <div class="feat"><b>列印考題限時寫</b><p>題庫裡每題都能單獨開啟、列印，照考場節奏限時寫，寫完再對解析。</p></div>
    <div class="feat"><b>AI 改卷找盲點</b><p>寫完把手寫解答拍照丟給 AI，對照題解逐步批改，找出卡住的觀念。{a('#ai','怎麼問',ext=False)}</p></div>
  </div>
</section>

<section id="path">
  <h2>六步學習路徑</h2>
  <p class="sub">每個單元都照這個順序走一遍。</p>
  <ol class="path">
    <li style="--c:var(--d1)"><div class="n">STEP 1</div><h3>定方向</h3><p>全科先看出題頻率熱圖和讀書策略影片；每個單元開始前，先花 15 分鐘看單元總覽，知道這單元考什麼。</p><span class="t">全科 30 分鐘＋每單元 15 分鐘</span></li>
    <li style="--c:var(--d2)"><div class="n">STEP 2</div><h3>懂原理</h3><p>讀觀念講義，或看講義影片，選一種就好。第一次接觸、覺得抽象，先看動畫版；想知道公式怎麼來，讀教科書。</p><span class="t">每單元 2–3 小時</span></li>
    <li style="--c:var(--d6)"><div class="n">STEP 3</div><h3>試一題</h3><p>還沒準備好也先寫一題。寫不出來沒關係，卡過一次，後面看講義和解答時才知道自己在找什麼。</p><span class="t">30 分鐘</span></li>
    <li style="--c:var(--d3)"><div class="n">STEP 4</div><h3>記公式</h3><p>懂了原理再背。用公式記憶影片，配合單元總覽的「必須自己背」清單；有閃卡的單元，翻閃卡自我測驗。</p><span class="t">每單元約 1 小時</span></li>
    <li style="--c:var(--d4)"><div class="n">STEP 5</div><h3>練題目</h3><p>列印考題限時自己寫，只看考卷會給的公式。寫完或卡住 5 分鐘以上，才看解題影片。寫錯就打卡選原因，過幾天會排回來重寫。</p><span class="t">每題 30–40 分鐘</span></li>
    <li style="--c:var(--d5)"><div class="n">STEP 6</div><h3>問到懂</h3><p>讓 AI 改你的手寫解答、指出盲點；還是不懂就丟進 NotebookLM 追問，直到能自己講給別人聽。</p><span class="t">隨時</span></li>
  </ol>
  <div class="tip">
    <b>三個原則</b>
    <ul class="rules">
      <li><b>解題影片一定在自己寫過之後才看。</b>先看再寫會產生「我懂了」的錯覺，到考場還是寫不出來。</li>
      <li><b>讀資料不超過總時間的三分之一</b>，其餘時間都拿來練題。已有基礎的人，看完單元總覽就可以直接試寫，寫不出來再回講義查。</li>
      <li><b>答案和題解對不上，不一定是你錯。</b>部分題解仍在校對中，歡迎{fb}，你的回報會讓題解更正確。</li>
    </ul>
  </div>
</section>

<section id="units">
  <h2>各單元教材</h2>
  <p class="sub">依建議讀書順序排列，點開即可看到該單元全部教材。</p>{lc_tip}{fc_tip}
  {units_html}{topic_html}{bk_box}
</section>

<section id="plan">
  <h2>進度表範例</h2>
  <p class="sub">依你距離考試的時間選一個，照自己的步調調整。</p>
  <div class="tabs" role="tablist">
    <button role="tab" aria-selected="true" data-t="w8">8 週衝刺</button>
    <button role="tab" aria-selected="false" data-t="w12">12 週穩讀</button>
  </div>
  <div class="tablewrap" id="w8"><table><thead><tr><th>時間</th><th>單元</th><th>要做的事</th></tr></thead><tbody>{self.schedule_rows(8)}</tbody></table></div>
  <div class="tablewrap" id="w12" hidden><table><thead><tr><th>時間</th><th>單元</th><th>要做的事</th></tr></thead><tbody>{self.schedule_rows(12)}</tbody></table></div>
</section>

<section id="ai">
  <h2>怎麼跟 AI 協作</h2>
  <p class="sub">把 AI 當成隨時可以問的家教和改卷老師。下面幾種問法可以直接複製使用。</p>
  <div class="prompts">
    <div class="prompt"><b>AI 改卷</b>上傳手寫解答照片和題解，問：<code>請逐步對照題解批改我的解答，標出第一個出錯的步驟，說明我缺的是哪個觀念，不要直接重寫給我。</code></div>
    <div class="prompt"><b>卡在某一步</b>貼上題目和你算到的地方，問：<code>我算到這裡就卡住了，下一步為什麼要這樣做？先不要給我答案，給我提示。</code></div>
    <div class="prompt"><b>確認真的懂了</b>讀完一個觀念後，問：<code>請出 3 題考這個觀念的小題，等我回答後再告訴我對不對。</code></div>
    <div class="prompt"><b>公式從哪來</b>對一條公式問：<code>這條公式的物理意義是什麼？每個變數變大時結果會怎麼變？</code></div>
  </div>
</section>
</main>

<footer><div class="wrap">
  <p><b>使用須知：</b>本站內容由作者整理並借助 AI 產生，已盡力校對，但仍可能有錯誤；請以現行規範與正式教材為準。</p>
  <p><b>發現錯誤或有建議？</b>{a(feedback,'填寫勘誤回報') if feedback else '歡迎回報'}（需 GitHub 帳號，免費註冊），每一則回報都會讓這份教材更好。</p>
  <p>考古題來源：考選部公開試題。 ・ {a(wiki,f'題庫儀表板（全部 {self.n_q} 題）',ext=False)}</p>
</div></footer>

<script>
document.querySelectorAll('.tabs button').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('.tabs button').forEach(x => x.setAttribute('aria-selected', x === b));
  ['w8','w12'].forEach(id => document.getElementById(id).hidden = id !== b.dataset.t);
}}));
</script>
{lc_js}{rd_js}{self.textbooks()}{fc_js}{bk_js}{gc_html}
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    repo = Path(args.repo).resolve()
    s = Site(repo)
    html = s.build()
    out = Path(args.out) if args.out else repo / "start.html"
    out.write_text(html, encoding="utf-8")
    print("wrote", out)
    if s.missing:
        print("⚠ 以下相對連結在 repo 找不到檔案（可能尚未建立或尚未 push）：")
        for m in sorted(set(s.missing)):
            print("   ", m)


if __name__ == "__main__":
    main()
