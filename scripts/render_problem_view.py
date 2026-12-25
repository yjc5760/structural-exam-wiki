#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由題解正本重新渲染 study/problems-view/<id>.html（只換 <main> 內容，頁首按鈕、樣式、腳本保留）

用法：python scripts/render_problem_view.py SS-2003-2 [SS-2003-3 ...]（根目錄或科目資料夾皆可；一次只處理同一科）
  - 來源：raw/solutions/<id>/<id>.md（解題內容唯一正本）
  - 若有 raw/solutions/<id>/<id>-problem.md（題目正本：考卷原文＋判讀清單），渲染在解析之前（2026-11-02 起試做）
  - 數學式先保護再還原（$$…$$、$…$），避免 markdown 吞掉 < > _ *
  - 清單前一行是普通文字時先補空行，否則 Python-Markdown 不認清單（2026-11-09 由 SA 的 md2view.py 併入）
  - 引言（> …）後緊接清單時也補空行，否則清單被吃進引言（2026-11-11 RC 搬入時加）
  - 正本有 **分析法：** 且頁首有 <p class="meta2">（SA 頁面）時，同步頁首的分析法欄位
  - [[ID]] 轉為藍色徽章，同科有題目頁時可點，舊 wiki 的概念代號改連全站搜尋（2026-12-25 起）；正本內的相對路徑（圖片 src 與連結 href）改指 ../../raw/solutions/<id>/
  - 頁面不存在時，以同目錄任一既有頁為版型，頁首（題號、年份、主副分類、單元／講義按鈕）依索引重設
  - 加 --fix-header：既有頁也依索引重設頁首（python scripts/render_problem_view.py --fix-header SA-2026-1 …）
  - 加 --fix-follow XX（科目代碼，不接題號）：該科全部頁面的「跟隨來源單元」腳本改認 textbook-／flashcards- 頁
    （從教科書、閃卡點進題目時，頁首按鈕也指向來源單元；只改該段腳本，可重複執行；2026-12-23 起）
    RC、SM 另把按鈕目標改成「來源單元真的有該頁才改」；新增單元總覽或講義後要再跑一次
  - 加 --fix-empty-nav XX：只補該科空的頁首按鈕列，不重渲染內文（2026-12-23 起）
  - 頁首按鈕列（SA .hbtns、RC .navbtns）沒有任何單元頁可連時，改放「從這裡開始」與「儀表板」兩顆（2026-12-23 起）
  - 加 --fix-ui XX：該科全部頁面補手機／列印樣式與頁首工具列（從這裡開始、儀表板、練習卷 PDF、解題影片），
    並把內文裡還是純文字的題號、舊概念代號徽章換成連結；不重渲染內文，可重複執行（2026-12-25 起）。SS 另把歷來四版內嵌樣式與來源追蹤腳本統一成一版。
    新增練習卷或解題影片（start-links.json）後要再跑一次；已有工具列的頁面，單題重渲染時會自動更新
  - 頁首的信任標章（<!--trust-->…<!--/trust-->）不在 <main> 內，重渲染會保留；狀態更新請跑 scripts/build_kb_index.py
需要：pip install markdown
"""
import html, json, posixpath, re, sys
from pathlib import Path
from urllib.parse import quote

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import study_links
import markdown

# 2026-11-08 移到知識庫根目錄 scripts/（五科共用）；科目資料夾依題號前兩碼決定
REPO = Path(__file__).resolve().parent.parent
ROOT = VIEW = None


def set_subject(qid):
    global ROOT, VIEW
    cwd = Path.cwd()
    ROOT = cwd if (cwd / "raw/json/question_index.json").exists() else REPO / qid.split("-")[0]
    if not (ROOT / "raw/solutions").is_dir():
        sys.exit(f"找不到 {ROOT}/raw/solutions")
    VIEW = ROOT / "study/problems-view"
FENCE = re.compile(r"^\s*(```|~~~)")
ITEM = re.compile(r"^\s{0,3}(?:[-*+]|\d+[.)])\s")


def pre(text):
    """清單前一行是普通文字時補一個空行（Python-Markdown 要求清單前有空行；
    SA 的 md2view.py 一直這樣做，2026-11-09 SA 搬入時併入）"""
    out, infence, prev = [], False, ""
    for line in text.split("\n"):
        if FENCE.match(line):
            infence = not infence
        if (not infence and ITEM.match(line) and prev.strip() and not ITEM.match(prev)
                and (prev.lstrip().startswith(">")  # 引言後緊接清單：補空行結束引言（2026-11-11 RC 搬入時加，RC-2009-1）
                     or not prev.startswith(("    ", "\t", "|", ">")))):
            out.append("")
        out.append(line)
        prev = line
    return "\n".join(out)


BADGE = 'background:#e3f2fd;color:#1565c0;border-radius:8px;padding:1px 7px;font-size:.88em;font-weight:600'


# 舊七層 wiki 的概念代號 → 全站搜尋用的關鍵字（wiki 已封存，代號本身沒有頁面可連）
CONCEPTS = {
    "INFLUENCE-LINE": "影響線", "MULLER-BRESLAU-PRINCIPLE": "Müller-Breslau", "FORCE-METHOD": "諧合變位法",
    "DEGREE-OF-INDETERMINACY": "靜不定度", "CONJUGATE-BEAM-METHOD": "共軛梁法", "SLOPE-DEFLECTION-EQUATION": "傾角變位法",
    "SWAY-FRAME": "有側移剛架", "SWAY-EQUATION": "層剪力", "FIXED-END-MOMENT": "固端彎矩",
    "MODIFIED-SLOPE-DEFLECTION": "遠端鉸接", "VIRTUAL-WORK": "虛功法", "TRUSS-SECTION-METHOD": "截面法",
    "STIFFNESS-MATRIX": "勁度矩陣", "MATRIX-DISPLACEMENT-METHOD": "矩陣位移法", "CHORD-ROTATION": "弦轉角",
    "CARRY-OVER-FACTOR": "傳遞係數", "MOMENT-DISTRIBUTION-METHOD": "彎矩分配法", "GERBER-BEAM": "Gerber",
    # SD（2026-12-25）
    "modal_superposition": "振態疊加", "response_spectrum_analysis": "反應譜", "SRSS_combination": "SRSS",
    "shear_frame_stiffness": "剪力屋架", "modal_participation_factor": "振態參與", "effective_modal_mass": "有效振態質量",
    "spectral_displacement": "譜位移", "base_isolation_principle": "隔震原理", "friction_pendulum_system": "摩擦單擺",
    "FPS_equivalent_stiffness": "FPS", "isolation_period": "隔震週期", "sliding_isolation": "滑動",
    "effective_lateral_stiffness": "等效勁度", "seismic_isolation_design": "隔震設計", "SD-C-011": "設計反應譜",
    # RC（2026-12-25）
    "RC-U4-equivalent-load-method": "等效載重", "RC-U4-secondary-moment": "二次彎矩", "RC-U4-pressure-line": "壓力線",
    "RC-U4-concordant-tendon": "一致腱", "RC-U4-propped-cantilever-reactions": "二次反力",
}


def badge(m):
    """[[ID]] → 徽章；同科有該題目頁就做成連結，舊概念代號連到全站搜尋"""
    i = m.group(1)
    if i in CONCEPTS:
        return (f'<a href="../../../kb/search.html#q={quote(CONCEPTS[i])}" style="{BADGE};text-decoration:none">'
                f'🔎 {CONCEPTS[i]}</a>')
    if VIEW and re.fullmatch(r"[A-Z]{2}-\d{4}-\d+", i) and (VIEW / f"{i}.html").exists():
        return f'<a href="../../study/problems-view/{i}.html" style="{BADGE};text-decoration:none">{i}</a>'
    return f'<span style="{BADGE}">{html.escape(i)}</span>'


# 正本用反引號寫的題號（`RC-2012-3`）：題目頁存在就同樣做成徽章連結，不存在就保留原樣（2026-12-25）
CODE_ID = re.compile(r"(?<!`)`([A-Z]{2}-\d{4}-\d+)`(?!`)")
CODE_ID_HTML = re.compile(r"<code>([A-Z]{2}-\d{4}-\d+)</code>")


def code_badge(m):
    return badge(m) if VIEW and (VIEW / f"{m.group(1)}.html").exists() else m.group(0)


def render_md(qid, text):
    text = text.replace("\x00", "")
    store = []

    def keep(m):
        store.append(m.group(0))
        return f"\u0000M{len(store) - 1}\u0000"

    text = re.sub(r"\$\$.+?\$\$", keep, text, flags=re.S)
    text = re.sub(r"(?<![\\$])\$(?!\$)[^\n$]+?\$", keep, text)
    text = re.sub(r"\[\[([^\]]+)\]\]", badge, text)
    text = CODE_ID.sub(code_badge, text)
    # Python-Markdown 會把「斜體內含粗體」拆壞（*a **b** c* → <em>a </em><em>b</em>…），
    # 故先把程式碼以外的 **粗體** 轉成 <strong>
    parts = re.split(r"(```.*?```|`[^`\n]+`)", text, flags=re.S)
    text = "".join(pt if i % 2 else re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", pt)
                   for i, pt in enumerate(parts))
    out = markdown.markdown(pre(text), extensions=["tables", "fenced_code", "nl2br"])

    def rel(m):
        # 正本裡的相對路徑以 raw/solutions/<id>/ 為基準；頁面在 study/problems-view/，要改指回去
        # （2026-12-20 起 href 也改：舊版只改圖片 src，XX-YYYY-N-problem.md 與跨題 ../XX-…/….md 連結全 404）
        attr, url = m.group(1), m.group(2)
        if not re.match(r"(https?:|mailto:|data:|#|/|\.\./\.\./)", url):
            url = "../../" + posixpath.normpath(f"raw/solutions/{qid}/{url}")
        return f'{attr}="{url}"'

    out = re.sub(r'\b(src|href)="([^"]+)"', rel, out)
    out = re.sub("\u0000M(\\d+)\u0000", lambda m: html.escape(store[int(m.group(1))], quote=False), out)
    return out


def _load_meta():
    """索引（moduleId → 紀錄）與命題大綱子項名稱（id → name）"""
    idx = json.loads((ROOT / "raw/json/question_index.json").read_text(encoding="utf-8"))
    rows = idx["questions"] if isinstance(idx, dict) else idx
    rows = {r["moduleId"]: r for r in rows} if isinstance(rows, list) else rows
    names = {}

    def walk(o):
        if isinstance(o, dict):
            if "id" in o and "name" in o:
                names[o["id"]] = o["name"]
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(json.loads((REPO / "syllabus_taxonomy.json").read_text(encoding="utf-8")))
    return rows, names


def sync_header(t, qid, rows, names, method=None):
    """頁首（<title>、<h1>、SA meta2／SD sub、單元／講義按鈕）依索引重設（2026-12-20 修正：
    借他題頁當版型時，舊版只換 SS/RC/SM 的標題格式，SA/SD 頁首與所有科的按鈕都留著版型題的題號、年份、單元）"""
    rec = rows.get(qid)
    hm = re.search(r"<header>.*?</header>", t, re.S)
    if not rec or not hm:
        print(f"  ⚠️ {qid}：索引無此題或頁面無 <header>，頁首未同步")
        return t
    h = re.sub(r"<!--trust-->.*?<!--/trust-->", "\u0001", hm.group(0), flags=re.S)
    trust = re.search(r"<!--trust-->.*?<!--/trust-->", hm.group(0), re.S)
    new, subj = rec["primaryTopicId"], qid.split("-")[0]
    nshort, nname = new.split("-", 1)[1], names.get(new, rec.get("primaryTopicName", ""))
    secs = [s for s in rec.get("secondaryTopicIds") or [] if s]
    yr = f'{rec["year"]} 年（民國 {rec.get("rocYear", rec["year"] - 1911)}）'
    oq = re.search(r"<h1>\s*([A-Z]{2}-\d{4}-\d+)", h)
    if oq and oq.group(1) != qid:
        h = h.replace(oq.group(1), qid)
        t = re.sub(r"(<title>[^<]*?)" + re.escape(oq.group(1)), lambda m: m.group(1) + qid, t, count=1)
    # 按鈕：版型題的子項 → 本題主分類
    om = re.search(rf"(?:unit|lecture)-({subj}-U\d+-\d+)\.html", h)
    if om and om.group(1) != new:
        old = om.group(1)
        oshort, oname = old.split("-", 1)[1], names.get(old)
        h = h.replace(old, new)
        if oname:
            h = h.replace(oname, nname)
        h = re.sub(rf"(?<![\w-]){re.escape(oshort)}(?![\w-])", nshort, h)
    # SA／SD：<h1>題號　子項名稱</h1>
    h = re.sub(rf"<h1>{re.escape(qid)}　[^<]*</h1>", f"<h1>{qid}　{nname}</h1>", h)
    # SA：meta2（分析法由正本 **分析法：** 同步，無則用索引）
    if '<p class="meta2">' in h:
        segs = [f"主分類 <b>{new}</b> {nname}"]
        if secs:
            segs.append("副分類 " + "、".join(f"<b>{s}</b> {names.get(s, '')}".rstrip() for s in secs))
        segs.append(yr)
        if method or rec.get("analysisMethod"):
            segs.append(html.escape(method or rec["analysisMethod"], quote=False))
        h = re.sub(r'(<p class="meta2">).*?(</p>)', lambda m: m.group(1) + " ｜ ".join(segs) + m.group(2), h, count=1, flags=re.S)
    # SD：<div class="sub">
    if '<div class="sub">' in h:
        segs = [f"主分類 {new} {nname}"] + (["副分類 " + "、".join(secs)] if secs else []) + [yr]
        line = " ｜ ".join(segs) + (f"｜ {rec['analysisMethod']}" if rec.get("analysisMethod") else "")
        h = re.sub(r'(<div class="sub">).*?(</div>)', lambda m: m.group(1) + line + m.group(2), h, count=1, flags=re.S)
    # 該子項沒有單元總覽／講義頁時拿掉那顆按鈕（與既有頁的慣例相同，如 SA 的空 hbtns）
    def _drop(a):
        if (ROOT / "study" / a.group(1)).exists():
            return a.group(0)
        print(f"  ・{qid}：study/{a.group(1)} 不存在，頁首拿掉這顆按鈕")
        return ""
    h = re.sub(r'<a\b[^>]*href="\.\./((?:unit|lecture)-[^"]+\.html)"[^>]*>.*?</a>\n?', _drop, h, flags=re.S)
    if (ROOT / "start.html").exists():
        h = fill_empty_nav(h)
    if 'class="back' in hm.group(0) and 'class="back' not in h:
        # SM 頁首按鈕全被拿掉時，比照既有頁改放「回題庫瀏覽」
        h = h.replace("</header>", '<a class="back quick" href="../../index.html">&#128218; 回題庫瀏覽</a></header>', 1)
    h = h.replace("\u0001", trust.group(0) if trust else "")
    return t[:hm.start()] + h + t[hm.end():]


EMPTY_NAV = re.compile(r'(<(div|span|p)\b[^>]*class="(hbtns|navbtns)"[^>]*>)\s*(</\2>)')


def fill_empty_nav(h):
    """頁首按鈕列是空的（所屬子項沒有教材；SA .hbtns、RC .navbtns）→ 放起點頁與儀表板，避免頁首無路可走"""
    def _btn(m):
        a, b = ("b-study", "b-lect") if m.group(3) == "hbtns" else ("quick", "lect")
        return (f'{m.group(1)}<a class="{a}" href="../../start.html">🧭 從這裡開始</a>'
                f'<a class="{b}" href="../../index.html">🗂️ 儀表板</a>{m.group(4)}')
    return EMPTY_NAV.sub(_btn, h, count=1)


def fix_empty_nav(subj):
    """只補空的頁首按鈕列，不重渲染內文；換行不變，可重複執行"""
    if not (REPO / subj / "start.html").exists():
        sys.exit(f"{subj}/start.html 不存在")
    n = 0
    for p in sorted((REPO / subj / "study/problems-view").glob("*.html")):
        t = p.read_bytes().decode("utf-8")
        new = fill_empty_nav(t)
        if new != t:
            p.write_bytes(new.encode("utf-8"))
            n += 1
    print(f"{subj}：補上返回按鈕 {n} 頁")


# RC、SM 舊腳本：不管來源單元有沒有該頁就改連結（SM 還指向已停用的 study-），RC 只改連結不改字
OLD_BODY = re.compile(
    r"""[ \t]*var q\s?=\s?document\.querySelector\('(?:header )?a\.quick'\).*?(?=\r?\n[ \t]*\}\s?catch)""", re.S)
NEW_BODY = "/*units*/"


def fix_targets(subj, t, names):
    """RC／SM 的來源追蹤改成：只在來源單元真的有總覽／講義時才改按鈕，連結與文字一起改"""
    if subj not in ("RC", "SM"):
        return t
    study = REPO / subj / "study"
    have = lambda k: {p.stem[len(k) + 1:]: names.get(p.stem[len(k) + 1:], "")  # noqa: E731
                      for p in sorted(study.glob(f"{k}-{subj}-U*.html"))}
    dump = lambda o: json.dumps(o, ensure_ascii=False)  # noqa: E731
    eol = "\r\n" if "\r\n" in t else "\n"
    body = eol.join((
        f"  {NEW_BODY}var units={dump(list(have('unit')))}, lects={dump(have('lecture'))}, sh=u.slice(3);",
        "  var q=document.querySelector('header a.quick'), l=document.querySelector('header a.lect');",
        "  if(q && units.indexOf(u)>=0){ q.href='../unit-'+u+'.html'; q.textContent='\U0001F4CA '+sh+' 單元總覽'; }",
        "  if(l && u in lects){ l.href='../lecture-'+u+'.html'; l.textContent='\U0001F4DA '+sh+' '+lects[u]+' 講義'; }"))
    done = re.compile(r"[ \t]*" + re.escape(NEW_BODY) + r".*?(?=\r?\n[ \t]*\}\s?catch)", re.S)
    return (done if NEW_BODY in t else OLD_BODY).sub(lambda m: body, t, count=1)


FOLLOW = re.compile(rb"\(\?:(?:unit\|)?study\|lecture\|formula-given\)-\(([A-Z]{2}-U\\d\+?-\\d\+?)\)\\\.html")


def fix_follow(subj):
    """來源追蹤比對式補上 textbook-／flashcards-（分冊頁名帶 -flexure 之類的尾碼）；以位元組處理，換行不變"""
    global ROOT
    ROOT = REPO / subj
    names = _load_meta()[1]
    n = miss = 0
    for p in sorted((REPO / subj / "study/problems-view").glob("*.html")):
        b = p.read_bytes()
        new = FOLLOW.sub(lambda m: b"(?:unit|study|lecture|formula-given|textbook|flashcards)-(" + m.group(1) + rb")(?:-[a-z]+)?\.html", b)
        new = fix_targets(subj, new.decode("utf-8"), names).encode("utf-8")
        if new != b:
            p.write_bytes(new)
            n += 1
        elif b"textbook|flashcards" not in b:
            miss += 1
            print(f"  ⚠️ {p.name}：找不到來源追蹤腳本")
    print(f"{subj}：更新 {n} 頁" + (f"，{miss} 頁沒有來源追蹤腳本" if miss else ""))


UI_CSS = """<style id="pv-ui">/* 題目頁共用：工具列、手機、列印（render_problem_view.py --fix-ui 產生，勿手改；2026-12-25） */
.katex{position:relative}pre{overflow-x:auto}
header .tools{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
header .tools a{display:inline-block;font-size:.82em;color:#fff;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.35);padding:4px 12px;border-radius:14px;text-decoration:none}
header .tools a:hover{background:rgba(255,255,255,.34)}
@media screen and (max-width:760px){header{padding:16px 14px}main{padding:16px 12px 60px}
main table{display:block;overflow-x:auto;max-width:100%}main th,main td{min-width:5em}
main p,main li,main blockquote,summary{overflow-wrap:anywhere}main p{overflow-x:auto;overflow-y:hidden}
main li .katex{display:inline-block;max-width:calc(100% - 1.2em);overflow-x:auto;overflow-y:hidden;vertical-align:middle}main li .katex-display>.katex{display:block}
.katex-display{max-width:100%}details.prob{padding:10px 12px!important}
header .quick,header .lect{margin-right:6px;margin-left:0!important}}
@media print{@page{size:A4;margin:14mm 13mm}body{background:#fff;font-size:10.5pt;line-height:1.6}
header{background:none!important;color:#000;padding:0 0 6px;border-bottom:2px solid #0d47a1}header h1{color:#0d47a1!important}
header a:not(.trust),header .tools{display:none!important}main{max-width:none;padding:8px 0;border:0}
*{-webkit-print-color-adjust:exact;print-color-adjust:exact}h1,h2,h3,h4{break-after:avoid}tr,img,pre,blockquote{break-inside:avoid}
pre{white-space:pre-wrap}.katex-display{overflow:visible}}
</style>"""

# SS 題目頁的內嵌樣式（四版合一：取最完整的一版加上 pre／blockquote；2026-12-25）
SS_CSS = """<style>
:root{--ac:#1565c0;--ac2:#e3f2fd;--bg:#f7f9fb;--card:#fff;--ink:#263238;--mut:#607d8b;--bd:#dfe6ea}
*{box-sizing:border-box}
body{margin:0;font-family:"Microsoft JhengHei","Noto Sans TC",-apple-system,sans-serif;
  background:var(--bg);color:var(--ink);line-height:1.75;font-size:15.5px}
header{background:linear-gradient(135deg,#0d47a1,#1976d2 60%,#42a5f5);color:#fff;padding:22px 26px}
header h1{color:#fff;margin:0;font-size:1.15em;letter-spacing:.3px}
header .quick,header .lect{display:inline-block;margin-top:10px;font-size:.82em;padding:5px 14px;border-radius:16px;text-decoration:none}
header .quick{color:#0d47a1;background:#e3f2fd;border:1px solid #90caf9}
header .lect{margin-left:8px;color:#4a148c;background:#f3e5f5;border:1px solid #ce93d8}
header .quick:hover,header .lect:hover{background:#fff}
main{max-width:880px;margin:0 auto;padding:26px 22px 70px}
h1,h2,h3{color:#0d47a1}
h2{font-size:1.2em;border-left:6px solid var(--ac);padding-left:12px;margin:34px 0 14px}
h3{font-size:1.05em;margin:22px 0 8px}
p{margin:9px 0}
hr{border:none;border-top:1px solid var(--bd);margin:22px 0}
table{width:100%;border-collapse:collapse;margin:14px 0;font-size:.92em;background:#fff}
th,td{border:1px solid var(--bd);padding:7px 10px;text-align:left;vertical-align:top}
th{background:#eceff1;font-weight:600} tbody tr:nth-child(even){background:#fafcfd}
code{background:#eceff1;padding:1px 5px;border-radius:4px;font-size:.92em}
pre{background:#eceff1;padding:12px 14px;border-radius:8px;overflow-x:auto;font-size:.88em;line-height:1.5}
pre code{background:none;padding:0}
img{max-width:100%;display:block;margin:14px auto;border:1px solid var(--bd);border-radius:8px}
blockquote{border-left:4px solid #ffcc80;background:#fff3e0;margin:14px 0;padding:10px 16px;border-radius:0 8px 8px 0}
em{color:var(--mut)} strong{color:#1b2a33}
.katex-display{margin:12px 0!important;overflow-x:auto;overflow-y:hidden}
footer{text-align:center;color:var(--mut);font-size:.8em;padding:22px;border-top:1px solid var(--bd)}
</style>"""


def ss_follow():
    """SS 來源追蹤腳本：只在來源單元有總覽／講義時改按鈕；沒有講義的單元（如 U2-2）把講義鈕收起來，避免單元與講義對不上"""
    names = _load_meta()[1]
    dump = lambda k: json.dumps({p.stem[len(k) + 1:]: names.get(p.stem[len(k) + 1:], "")  # noqa: E731
                                 for p in sorted((ROOT / "study").glob(f"{k}-SS-U*.html"))}, ensure_ascii=False)
    return f"""<script>
/* 跟隨來源單元：若由 unit-/lecture-/textbook-/flashcards-SS-Un-m*.html 點入，
   兩顆按鈕改指向「來源那個單元」；直接開檔或來源不明時，維持本題主分類單元。
   來源單元沒有講義時收起講義鈕。（render_problem_view.py --fix-ui 產生） */
(function(){{
  var UN={dump("unit")},
      LE={dump("lecture")};
  var m=(document.referrer||'').match(/(?:unit|study|lecture|formula-given|textbook|flashcards)-(SS-U\\d-\\d)(?:-[a-z]+)?\\.html/);
  if(!m||!(m[1] in UN))return;
  var u=m[1],code=u.replace('SS-',''),q=document.querySelector('header .quick'),l=document.querySelector('header .lect');
  if(q){{q.href='../unit-'+u+'.html';q.title=u+' '+UN[u]+' 單元總覽';q.textContent='\\uD83D\\uDD0D '+code+' 單元總覽';}}
  if(l&&u in LE){{l.href='../lecture-'+u+'.html';l.title=u+' '+LE[u]+' 觀念講義';l.textContent='\\uD83D\\uDCDA '+code+' '+LE[u]+' 講義';}}
  else if(l)l.style.display='none';
}})();
</script>"""


def apply_ui(t, qid, videos, follow=None):
    """補（或更新）頁首工具列與 UI_CSS；只動 <main> 以外的部分"""
    i, j = t.index("<main>"), t.rindex("</main>")
    head, mid, tail = t[:i], t[i:j], t[j:]
    if follow:  # SS：樣式與腳本統一
        head = re.sub(r"<style>.*?</style>", lambda m: SS_CSS, head, count=1, flags=re.S)
        tail = re.sub(r"<script>.*?</script>", lambda m: follow, tail, count=1, flags=re.S)
    head = re.sub(r'<style id="pv-ui">.*?</style>\n?', "", head, flags=re.S)
    head = head.replace("</head>", UI_CSS + "\n</head>", 1)
    b = []
    if (ROOT / "start.html").exists() and "../../start.html" not in re.sub(r"<!--tools-->.*?<!--/tools-->", "", head, flags=re.S):
        b += ['<a href="../../start.html">🧭 從這裡開始</a>', '<a href="../../index.html">🗂️ 儀表板</a>']
    if study_links.practice_pdf(ROOT, qid):
        b.append(f'<a href="../{study_links.practice_pdf(ROOT, qid)}" target="_blank" title="考卷原題＋作答紙，先自己寫再看解析">🖨️ 練習卷 PDF</a>')
    v = videos.get(qid, [])
    b += [f'<a href="{html.escape(u)}" target="_blank" rel="noopener" title="{html.escape(s)}">🎬 解題影片{" " + "①②③④⑤"[k] if len(v) > 1 else ""}</a>'
          for k, (s, u) in enumerate(v)]
    head = re.sub(r"<!--tools-->.*?<!--/tools-->\n?", "", head, flags=re.S)
    if b:
        head = head.replace("</header>", f'<!--tools--><div class="tools">{"".join(b)}</div><!--/tools-->\n</header>', 1)
    return head + mid + tail


OLD_BADGE = re.compile(rf'<span style="{re.escape(BADGE)}">([^<]+)</span>')


def refresh_badges(t):
    """既有頁面裡還是純文字的徽章（題號、舊概念代號）與反引號題號換成連結；認不得的代號原樣保留"""
    return CODE_ID_HTML.sub(code_badge, OLD_BADGE.sub(badge, t))


def fix_ui(subj):
    global ROOT, VIEW
    ROOT = REPO / subj
    VIEW = ROOT / "study/problems-view"
    videos = study_links.solution_videos(ROOT)
    follow = ss_follow() if subj == "SS" else None
    n = 0
    for p in sorted((ROOT / "study/problems-view").glob("*.html")):
        raw = p.read_bytes().decode("utf-8")
        new = refresh_badges(apply_ui(raw.replace("\r\n", "\n"), p.stem, videos, follow))
        if "\r\n" in raw:
            new = new.replace("\n", "\r\n")
        if new != raw:
            p.write_bytes(new.encode("utf-8"))
            n += 1
    print(f"{subj}：更新題目頁 {n} 頁（影片 {len(videos)} 題）")


def main(ids):
    if "--fix-ui" in ids:
        for s in [i for i in ids if not i.startswith("--")] or sys.exit("--fix-ui 後面要接科目代碼，例：--fix-ui SS"):
            fix_ui(s)
        return
    if "--fix-empty-nav" in ids:
        for s in [i for i in ids if not i.startswith("--")] or sys.exit("--fix-empty-nav 後面要接科目代碼，例：--fix-empty-nav RC"):
            fix_empty_nav(s)
        return
    if "--fix-follow" in ids:
        for s in [i for i in ids if not i.startswith("--")] or sys.exit("--fix-follow 後面要接科目代碼，例：--fix-follow SS"):
            fix_follow(s)
        return
    fix = "--fix-header" in ids
    ids = [i for i in ids if not i.startswith("--")]
    if len({q.split("-")[0] for q in ids}) > 1:
        sys.exit("一次只處理同一科的題號")
    set_subject(ids[0])
    rows, names = _load_meta()
    for qid in ids:
        md = ROOT / f"raw/solutions/{qid}/{qid}.md"
        page = VIEW / f"{qid}.html"
        tpl = page if page.exists() else next(VIEW.glob("*.html"))
        t = tpl.read_text(encoding="utf-8")
        body = render_md(qid, md.read_text(encoding="utf-8"))
        prob = ROOT / f"raw/solutions/{qid}/{qid}-problem.md"
        if prob.exists():
            # 題目正本（考卷原文＋判讀清單）放在解析之前；未確認時摺疊標題標「待確認」
            ptxt = prob.read_text(encoding="utf-8")
            state = "待確認" if "**待確認**" in ptxt else "已確認"
            body = ('<details class="prob" open style="background:#fffde7;border:1px solid #ffe082;'
                    'border-left:5px solid #f9a825;border-radius:0 10px 10px 0;padding:10px 18px;margin:0 0 26px">'
                    f'<summary style="cursor:pointer;font-weight:700;color:#e65100">📄 題目正本：考卷原文・附圖・判讀清單（{state}）</summary>'
                    + render_md(qid, ptxt) + "</details>\n" + body)
        m = re.search(r"^\*\*分析法：\*\*\s*(.+?)\s*$", md.read_text(encoding="utf-8"), re.M)
        if m:  # 頁首 meta2 的分析法欄位與正本同步（SA 頁面才有 meta2；2026-11-09 由 SA md2view.py 併入）
            def _meta2(g, meth=m.group(1)):
                segs = g.group(2).split(" ｜ ")
                if re.search(r"\d{4} 年（民國", segs[-1]):  # 尚無分析法欄位：附加，不覆蓋年份（2026-11-14 修正）
                    segs.append(meth)
                else:
                    segs[-1] = meth
                return g.group(1) + " ｜ ".join(segs) + g.group(3)
            t = re.sub(r'(<p class="meta2">)(.*?)(</p>)', _meta2, t, count=1, flags=re.S)
        new = re.sub(r"(<main>\n?).*?(\n?</main>)", lambda m: m.group(1) + body + m.group(2), t, count=1, flags=re.S)
        if tpl != page:
            # 借他題頁面當版型時，拿掉該題的信任標章（由 build_kb_index.py 重新加上，2026-11-28）
            new = re.sub(r"<!--trust-->.*?<!--/trust-->", "", new, flags=re.S)
            old = tpl.stem
            new = new.replace(f"raw/solutions/{old}/{old}.md", f"raw/solutions/{qid}/{qid}.md")
        if tpl != page or fix:
            # 新頁一律、既有頁加 --fix-header 時，頁首依索引重設（題號、年份、主副分類、單元／講義按鈕）
            new = sync_header(new, qid, rows, names, m.group(1) if m else None)
        if 'id="pv-ui"' in new:  # 已套用工具列的頁面：依本題的練習卷與影片重設
            new = apply_ui(new, qid, study_links.solution_videos(ROOT))
        eol = "\r\n" if page.exists() and b"\r\n" in page.read_bytes()[:4096] else "\n"  # 沿用既有頁的換行
        with open(page, "w", encoding="utf-8", newline=eol) as f:
            f.write(new)
        print(f"{qid} → {page.relative_to(ROOT)}（{len(body):,} 字元）")


if __name__ == "__main__":
    main(sys.argv[1:] or sys.exit(__doc__))
