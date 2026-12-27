#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""觀念講義 lecture-XX-Un-m.html 的連結、影片與閱讀功能（2026-12-23 起；可重複執行）。

用法：python3 scripts/add_material_links.py SS            # 該科全部講義
      python3 scripts/add_material_links.py SS --check    # 只檢查，不寫檔

- 導覽列：教科書、閃卡、觀念影片／動畫，取自 XX/study/data/start-links.json（與起點頁同一份），檔案存在才連；
  插在「單元總覽」之前，包在 <!--materials-->…<!--/materials--> 之間，重跑時整段換新
- 精選題的「🖨️ 練習卷」後面加「🎬 解題影片」（a.vidbtn），重跑時整批換新；該題沒有影片就不加
- 頁面沒有「從這裡開始」返回列、而該科有 start.html 時，一併補上
- 本文的純文字題號（XX-YYYY-N）加上題目頁連結；指向舊閱讀器 ../index.html#md=raw/solutions/… 的改連題目頁
- 自我檢測每題 <details> 加 data-k 代碼（瀏覽器進度的鍵）。只補沒有的：題目改字時代碼不動，既有紀錄才留得住
- head 放 lecture.css、lecture.js 與本頁資料 <script id="lec-data">
- 共用檔同步：scripts/lecture.css、scripts/lecture_store.js＋redo_pick.js＋lecture_app.js → XX/study/assets/lecture.css、lecture.js；
  scripts/dash_store.js → XX/study/assets/dash.js（題庫儀表板 XX/index.html 載入）
  （只改 scripts/ 的正本；§x.y 可點、目錄、急救版、打卡、計時、點圖放大都在 lecture.js，本文 HTML 不必為它們改寫）
- 講義本文是手工維護的 HTML，本腳本只動上述各處；換行（CRLF／LF）沿用原檔
單元總覽由 build_unit_page.py、教科書由 build_textbook.py 自動帶連結，不用跑本腳本。
"""
import hashlib, html, json, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import study_links

REPO = Path(__file__).resolve().parent.parent
KINDS = (("textbook", "教科書", "📗", "background:#e8f5e9;color:#2e7d32"),
         ("flashcards", "閃卡", "🃏", "background:#fff3e0;color:#e65100"))
BACK = ('<style>@media print{{#start-backlink{{display:none}}}}</style>'
        '<div id="start-backlink" style="font:14px/1.6 \'Noto Sans TC\',system-ui,sans-serif;padding:8px 16px;background:#2f4a5e;color:#fff">'
        '<a href="../start.html" style="color:#fff;text-decoration:none">← 從這裡開始（{} 學習路徑）</a></div>')

SHARED = {"lecture.css": ("lecture.css",), "lecture.js": ("lecture_store.js", "redo_pick.js", "lecture_app.js"),
          "dash.js": ("dash_store.js",)}
CSS_LINK, JS_TAG = '<link rel="stylesheet" href="assets/lecture.css">', '<script src="assets/lecture.js"></script>'
MARKS = {"SS": ["LRFD", "ASD"], "RC": ["USD", "WSD"]}  # 考點表可依設計法篩選的科目


def links(subj, u):
    out = []
    for key, name, icon, css in KINDS:
        for label, href in u.get(key) or []:
            f = href.rsplit("/", 1)[-1]
            if (REPO / subj / "study" / f).exists():
                t = name if label.strip() in ("", name) else f"{name}：{label}"
                out.append(f'  <a href="{f}" style="{css}">{icon} {html.escape(t)}</a>')
    v = [x for x in study_links.unit_videos(REPO / subj).get(u["id"], []) if x[0].startswith("觀念講義")]
    a = [f'<a href="{html.escape(h)}" target="_blank" rel="noopener" style="background:#ffebee;color:#b71c1c">🎬 {html.escape(t)}</a>'
         for t, h in ((t.replace("觀念講義（動畫版）", "觀念動畫").replace("觀念講義", "觀念影片", 1), h) for t, h in v)]
    if len(a) > 1:
        out.append(f"  <details><summary>🎬 觀念影片（{len(a)} 集）</summary><div>{''.join(a)}</div></details>")
    else:
        out += ["  " + x for x in a]
    return out


def video_buttons(t, root, unit):
    """精選題的練習卷按鈕後面接解題影片；回傳 (新 HTML, 按鈕數)"""
    t = re.sub(r'<a class="vidbtn".*?</a>', "", t, flags=re.S)
    vids, n = study_links.solution_videos(root, unit), [0]

    def add(m):
        v = vids.get(m.group(1), [])
        n[0] += len(v)
        return m.group(0) + "".join(
            f'<a class="vidbtn" href="{html.escape(h)}" target="_blank" rel="noopener" title="{html.escape(title)}（先自己寫過再看）">'
            f'🎬 解題影片{i if len(v) > 1 else ""}</a>' for i, (title, h) in enumerate(v, 1))

    return re.sub(r'<a class="pdfbtn" href="practice/([A-Z]{2}-\d{4}-\d+)-practice\.pdf".*?</a>', add, t, flags=re.S), n[0]


def test_keys(t):
    """自我檢測題補代碼：題目文字的雜湊，只補沒有 data-k 的"""
    used = set(re.findall(r'<details[^>]* data-k="([^"]+)"', t))

    def one(m):
        if "data-k=" in m.group(1):
            return m.group(0)
        q = re.sub(r"<[^>]+>|\s+", "", m.group(2))
        k, i = hashlib.sha1(q.encode("utf-8")).hexdigest()[:8], 0
        while k in used:
            i += 1
            k = hashlib.sha1(f"{q}{i}".encode("utf-8")).hexdigest()[:8]
        used.add(k)
        return f'<details{m.group(1)} data-k="{k}">' + m.group(0)[m.group(0).index(">") + 1:]

    a = t.index("<main")
    return t[:a] + re.sub(r"<details([^>]*)>\s*<summary[^>]*>(.*?)</summary>", one, t[a:], flags=re.S)


def page_data(t, subj, unit, dm):
    """lecture.js 要用的本頁資料。u 單元 s 科目 x 精選題 l 本科有講義的單元 y 最新考年 mk/m 設計法"""
    meta = study_links.lecture_meta_of(t)
    qs = set(re.findall(r'href="problems-view/([A-Z]{2}-\d{4}-\d+)\.html"', t))
    d = {"u": unit, "s": subj, "x": meta["x"], "y": max(int(q.split("-")[1]) for q in dm),
         "l": sorted(p.stem[8:] for p in (REPO / subj / "study").glob("lecture-*.html"))}
    if subj in MARKS:
        d["mk"] = MARKS[subj]
        d["m"] = {q: dm[q] for q in sorted(qs) if dm.get(q) in MARKS[subj] + ["混合"]}
    return f'<script type="application/json" id="lec-data">{study_links.js(d)}</script>'


def sync_shared(subj, check):
    for name, parts in SHARED.items():
        t = "\n".join((REPO / "scripts" / x).read_text(encoding="utf-8").strip() for x in parts) + "\n"
        if name.endswith(".js"):
            t = "/* 由 scripts/add_material_links.py 產生，勿直接改；正本是 scripts/" + "、scripts/".join(parts) + " */\n" + t
        p = REPO / subj / "study/assets" / name
        if (p.read_text(encoding="utf-8") if p.exists() else "") != t:
            print(f"assets/{name}：" + ("待更新" if check else "已更新"))
            if not check:
                p.write_text(t, encoding="utf-8", newline="\n")


def main(subj, check):
    root = REPO / subj
    data = json.loads((root / "study/data/start-links.json").read_text(encoding="utf-8"))
    dm = {q["moduleId"]: q.get("designMethod") for q in
          json.loads((root / "raw/json/question_index.json").read_text(encoding="utf-8"))["questions"]}
    sync_shared(subj, check)
    for u in data["units"]:
        p = root / f"study/lecture-{u['id']}.html"
        if not p.exists():
            continue
        with open(p, encoding="utf-8", newline="") as f:
            raw = f.read()
        eol = "\r\n" if "\r\n" in raw else "\n"
        t = raw.replace("\r\n", "\n")
        ls = links(subj, u)
        t = re.sub(r"[ \t]*<!--materials-->.*?<!--/materials-->\n", "", t, flags=re.S)
        if ls:
            block = "  <!--materials-->\n" + "\n".join(ls) + "\n  <!--/materials-->\n"
            nav = re.search(r"<nav\b.*?</nav>", t, re.S)
            m = nav and re.search(r'[ \t]*<a [^>]*href="unit-' + re.escape(u["id"]) + r'\.html"', nav.group(0))
            at = nav.start() + m.start() if m else (nav.end() - len("</nav>") if nav else None)
            if at is None:
                print(f"⚠️ {p.name}：找不到 <nav>，未處理")
                continue
            t = t[:at] + block + t[at:]
        if "start-backlink" not in t and (root / "start.html").exists():
            t = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + BACK.format(subj), t, count=1)
        # 2026-12-27 起手機樣式與練習卷按鈕樣式都在 lecture.css，舊的內嵌版拿掉
        t = re.sub(r'<style id="(?:mobile|pdfbtn)-css">.*?</style>\n?', "", t, flags=re.S)
        t = re.sub(r'href="\.\./index\.html#md=raw/solutions/([A-Z]{2}-\d{4}-\d+)/\1\.md[^"]*"(?: target="_blank")?',
                   lambda m: f'href="problems-view/{m.group(1)}.html" target="_blank"'
                   if (root / f"study/problems-view/{m.group(1)}.html").exists() else m.group(0), t)
        t, nid = study_links.link_ids(t, root, ' class="qlink" target="_blank"')
        t, nv = video_buttons(t, root, u["id"])
        t = test_keys(t)
        t = re.sub(r'\n?<script type="application/json" id="lec-data">.*?</script>', "", t, flags=re.S).replace("\n" + JS_TAG, "")
        if CSS_LINK not in t:
            print(f"⚠️ {p.name}：head 沒有 {CSS_LINK}，未處理")
            continue
        t = t.replace(CSS_LINK, CSS_LINK + "\n" + JS_TAG + "\n" + page_data(t, subj, u["id"], dm), 1)
        new = t.replace("\n", eol)
        if new != raw and not check:
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(new)
        print(f"{p.name}：{len(ls)} 個教材連結，解題影片 {nv}，新增題號連結 {nid}" + ("（無變動）" if new == raw else "（待更新）" if check else "，已更新"))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--check"]
    if len(a) != 1:
        sys.exit(__doc__)
    main(a[0], "--check" in sys.argv)
