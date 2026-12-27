#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""五科共用：教材、解題影片、練習卷的連結來源，以及題號自動連結（2026-12-25 起）。

供 build_unit_page／build_frequency／build_flashcards／build_textbook／build_start／render_problem_view／
add_material_links 匯入，本身不執行。連結一律讀 XX/study/data/start-links.json（與起點頁同一份），檔案存在才回傳。
root 是科目資料夾（如 SS/）；回傳的站內路徑以 study/ 為基準。
"""
import hashlib, json, re
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent


def units(root):
    p = Path(root) / "study/data/start-links.json"
    return json.loads(p.read_text(encoding="utf-8")).get("units", []) if p.exists() else []


def materials(root, unit):
    """{"unit"|"lecture"|"textbook"|"flashcards": [[標籤, 檔名], ...]}；只列 study/ 內存在的頁"""
    study = Path(root) / "study"
    u = next((x for x in units(root) if x.get("id") == unit), {})
    out = {}
    for k in ("unit", "lecture"):
        if (study / f"{k}-{unit}.html").exists():
            out[k] = [["", f"{k}-{unit}.html"]]
    for k, name in (("textbook", "教科書"), ("flashcards", "閃卡")):
        v = [["" if t.strip() in ("", name) else t.strip(), h.rsplit("/", 1)[-1]] for t, h in u.get(k) or []]
        v = [x for x in v if (study / x[1]).exists()]
        if v:
            out[k] = v
    return out


def solution_videos(root, unit=None):
    """{題號: [[說明, 網址], ...]}。同一題在不同單元可有不同影片；給 unit 時該單元的排前面"""
    out = {}
    for u in sorted(units(root), key=lambda x: x.get("id") != unit):
        for qid, title, url in u.get("solutions") or []:
            v = out.setdefault(qid, [])
            if url not in [x[1] for x in v]:
                v.append([title, url])
    return out


def unit_videos(root):
    """{單元: [[標題, 網址], ...]}：觀念講義、動畫版、教科書、公式記憶影片"""
    out = {}
    for u in units(root):
        v = []
        for k, name in (("lecture_video", "觀念講義"), ("lecture_anim", "觀念講義（動畫版）"),
                        ("textbook_videos", "教科書"), ("formula_video", "公式記憶")):
            x = u.get(k)
            if isinstance(x, str) and x:
                v.append([name, x])
            elif isinstance(x, list):
                v += [[t if t.startswith(name) else f"{name}：{t}", h] for t, h in x]
        out[u["id"]] = v
    return out


def practice_pdf(root, qid):
    """練習卷 PDF（以 study/ 為基準的路徑）；沒有就回空字串"""
    f = f"practice/{qid}-practice.pdf"
    return f if (Path(root) / "study" / f).exists() else ""


# 不動的區段：註解、圖、腳本、樣式、既有連結、程式碼、標題（章名會進導覽列）、導覽列、數學式、標籤本身
_SKIP = re.compile(
    r"<!--.*?-->|<(svg|script|style|a|code|pre|title|h1|h2|nav|button|header|footer)\b[^>]*>.*?</\1>"
    r"|\\\(.*?\\\)|\\\[.*?\\\]|\$\$.*?\$\$|<[^>]+>", re.S | re.I)
_ID = re.compile(r"(?<![A-Za-z0-9/_.-])([A-Z]{2}-\d{4}-\d+)(?![A-Za-z0-9/_-]|\.(?:html|md|pdf|svg|png))")


# 省略科目代號的短題號（2007-3）：只在 SHORT_ID 列出的科目啟用；日期（2026-11-21、2026-11）、年份區間不算題號。
# 緊接在他科題號後面的並列（SD-2010-1、2012-3）屬於他科，不連
SHORT_ID = {"RC"}
_SHORT = re.compile(r"(?<![A-Za-z0-9/_.–—~〜-])((?:19|20)\d{2}-\d{1,2})(?![A-Za-z0-9/_–—~〜-]|\.\d| ?月)")
_CHAIN = re.compile(r"([A-Z]{2})-\d{4}-\d+(?:[ 、,，／/與和及]+\d{4}-\d+)*[ 、,，／/與和及]+$")


def link_ids(html, root, attrs="", short_ids=None):
    """正文裡的純文字題號 → problems-view 連結；題目頁不存在就不連。回傳 (新 HTML, 連結數)。可重複執行。
    short_ids：短題號要不要連；None 時依 SHORT_ID（閃卡的短題號一律是本科，傳 True）"""
    root = Path(root).resolve()
    pv, n, subj = root / "study/problems-view", [0], root.name
    have = {p.stem for p in pv.glob("*.html")}
    use_short = subj in SHORT_ID if short_ids is None else short_ids

    def link(qid, text):
        n[0] += 1
        return f'<a{attrs} href="problems-view/{qid}.html">{text}</a>'

    def full(m):
        return link(m.group(1), m.group(1)) if m.group(1) in have else m.group(0)

    def short(m):
        qid = f"{subj}-{m.group(1)}"
        before = _CHAIN.search(re.sub(r"<[^>]+>", "", html[max(0, seg[0] + m.start() - 400):seg[0] + m.start()]))
        if qid not in have or (before and before.group(1) != subj):
            return m.group(0)
        return link(qid, m.group(1))

    def one(a, b):
        t = html[a:b]
        if use_short:
            seg[0] = a
            t = _SHORT.sub(short, t)  # 完整題號的年份前面是「-」，不會被這條吃到
        return _ID.sub(full, t)

    seg, out, at = [0], [], 0
    for m in _SKIP.finditer(html):
        out += [one(at, m.start()), m.group(0)]
        at = m.end()
    out.append(one(at, len(html)))
    return "".join(out), n[0]


# ---------- 閃卡：卡片代碼與各冊清單（2026-12-27 起；build_flashcards、build_start 共用） ----------
def card_id(card):
    """卡片代碼（瀏覽器進度的鍵）：題目去掉 LaTeX 排版與標點後的雜湊，所以補 $、改空格不會變。
    題目真的改字又是同一張卡時，在資料檔加 "id": "<舊代碼>" 留住既有紀錄"""
    if card.get("id"):
        return card["id"]
    s = card["q"].replace("\\tfrac", "\\frac")
    s = re.sub(r"\\(text|mathrm|operatorname|left|right|[,;! ])", "", s)
    s = re.sub(r"[\s$\\{}_^,.，、。；;：:？?！!（）()「」]", "", s)
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:8]


@lru_cache(maxsize=None)
def flashcard_decks(root):
    """本科各冊閃卡，照起點頁的單元順序：[{"k": 冊名, "t": 標題, "ids": [...], "old": 舊索引對照（與 ids 相同就省略）}]"""
    root = Path(root)
    p = HERE / "flashcards_legacy.json"
    legacy = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    files = {f.stem: f for f in sorted((root / "study/data").glob("flashcards-*.json"))}
    order = [h.rsplit("/", 1)[-1][:-5] for u in units(root) for _, h in u.get("flashcards") or []]
    out = []
    for k in [x for x in dict.fromkeys(order) if x in files] + [x for x in files if x not in order]:
        d = json.loads(files[k].read_text(encoding="utf-8"))
        deck = {"k": k, "t": f"{d['unit']} {d.get('part', '')}".strip(), "ids": [card_id(c) for c in d["cards"]]}
        if legacy.get(k) and legacy[k] != deck["ids"]:
            deck["old"] = legacy[k]
        out.append(deck)
    return out


# ---------- 講義進度（2026-12-27 起；add_material_links、build_start 共用） ----------
def lecture_meta_of(html):
    """一份講義的 {"q": 自我檢測代碼, "x": 精選題號（有練習卷按鈕的題）}"""
    return {"q": re.findall(r'<details[^>]* data-k="([^"]+)"', html),
            "x": list(dict.fromkeys(re.findall(r'<a class="pdfbtn" href="practice/([A-Z]{2}-\d{4}-\d+)-practice', html)))}


def lecture_meta(root):
    """{單元: {"q": [...], "x": [...], "n": {節 id: 導覽列短名}}}，供起點頁顯示進度"""
    out = {}
    for p in sorted((Path(root) / "study").glob("lecture-*.html")):
        t = p.read_text(encoding="utf-8")
        nav = re.search(r"<nav\b.*?</nav>", t, re.S)
        names = re.findall(r'<a href="#(s\d+[a-z]?)"[^>]*>(.*?)</a>', nav.group(0), re.S) if nav else []
        out[p.stem[8:]] = {**lecture_meta_of(t), "n": {k: re.sub(r"<[^>]+>|\s+", " ", v).strip() for k, v in names}}
    return out


# ---------- 教科書進度（2026-12-27 起；build_textbook 產生、build_start 讀） ----------
def textbook_meta(root):
    """{冊: {"n": {章 id: 短名}, "q": [蓋住重推代碼]}}，冊＝檔名去掉 textbook- 與 .html；供起點頁顯示進度"""
    out = {}
    for p in sorted((Path(root) / "study").glob("textbook-*.html")):
        t = p.read_text(encoding="utf-8")
        m = re.search(r'<script type="application/json" id="tb-data">(.*?)</script>', t, re.S)
        if m:
            out[p.stem[9:]] = {"n": json.loads(m.group(1))["n"], "q": re.findall(r'<details[^>]* data-k="([^"]+)"', t)}
    return out


# ---------- 單元總覽進度（2026-12-27 起；build_unit_page 產生、build_start 讀） ----------
def formula_id(f):
    """公式代碼（瀏覽器默寫紀錄的鍵）：公式名稱去空白後的雜湊。名稱改字但仍是同一條時，在資料檔加 "id": "<舊代碼>" """
    return f.get("id") or hashlib.sha1(re.sub(r"\s", "", f["nm"]).encode("utf-8")).hexdigest()[:8]


def unit_meta(root):
    """{單元: {"f": [必背公式代碼], "x": [近 6 考年的主考點題號；沒有就全部主考點], "r": 是否近 6 考年}}，供起點頁顯示進度"""
    root = Path(root)
    qs = json.loads((root / "raw/json/question_index.json").read_text(encoding="utf-8"))["questions"]
    recent = sorted({int(q["moduleId"].split("-")[1]) for q in qs})[-6:]
    out = {}
    for p in sorted((root / "study/data").glob("unit-*.json")):
        u = p.stem[5:]
        F = json.loads(p.read_text(encoding="utf-8"))["F"]
        pri = [q["moduleId"] for q in qs if q.get("primaryTopicId") == u]
        rq = [i for i in pri if int(i.split("-")[1]) in recent]
        out[u] = {"f": [formula_id(f) for f in F if f["lv"] == "must"], "x": rq or pri, "r": bool(rq)}
    return out


def js(obj):
    """嵌進 <script> 的 JSON"""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
