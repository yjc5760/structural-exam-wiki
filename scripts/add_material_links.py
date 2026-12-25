#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""觀念講義 lecture-XX-Un-m.html 導覽列加上本單元的教科書與閃卡連結（2026-12-23 起；可重複執行）。

用法：python3 scripts/add_material_links.py SS            # 該科全部講義
      python3 scripts/add_material_links.py SS --check    # 只檢查，不寫檔

- 連結與標籤取自 XX/study/data/start-links.json（與起點頁同一份），檔案存在才連
- 插在 <nav> 內「單元總覽」連結之前；包在 <!--materials-->…<!--/materials--> 之間，重跑時整段換新
- 頁面沒有「從這裡開始」返回列、而該科有 start.html 時，一併補上
- head 末尾沒有手機版樣式（<style id="mobile-css">，只限螢幕、不影響列印）時補上
- 本文的純文字題號（XX-YYYY-N）加上題目頁連結（2026-12-25 起；避開既有連結、圖、數學式、章名）
- 講義本文是手工維護的 HTML，本腳本只動上述四處；換行（CRLF／LF）沿用原檔
單元總覽由 build_unit_page.py、教科書由 build_textbook.py 自動帶連結，不用跑本腳本。
"""
import html, json, re, sys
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

MOBILE = r"""<style id="mobile-css">/* 手機：導覽列改單列左右滑、寬表格與長算式自己捲動；限 screen，不影響列印（2026-12-23） */
@media screen and (max-width:760px){nav{flex-wrap:nowrap!important;overflow-x:auto;-webkit-overflow-scrolling:touch}nav a{flex:0 0 auto;white-space:nowrap}
main table{display:block;overflow-x:auto;max-width:100%}.katex-display{max-width:100%}.fig{overflow-x:auto}.fig>svg{min-width:560px}
main p,main li,summary{overflow-wrap:anywhere}.katex{position:relative}main div{min-width:0}
main h2 .katex,main h3 .katex{display:inline-block;max-width:100%;overflow-x:auto;overflow-y:hidden;vertical-align:middle}}</style>"""


def links(subj, u):
    out = []
    for key, name, icon, css in KINDS:
        for label, href in u.get(key) or []:
            f = href.rsplit("/", 1)[-1]
            if (REPO / subj / "study" / f).exists():
                t = name if label.strip() in ("", name) else f"{name}：{label}"
                out.append(f'  <a href="{f}" style="{css}">{icon} {html.escape(t)}</a>')
    return out


def main(subj, check):
    data = json.loads((REPO / subj / "study/data/start-links.json").read_text(encoding="utf-8"))
    for u in data["units"]:
        p = REPO / subj / f"study/lecture-{u['id']}.html"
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
        if "start-backlink" not in t and (REPO / subj / "start.html").exists():
            t = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + BACK.format(subj), t, count=1)
        if 'id="mobile-css"' in t:  # 已有就換成現行版本
            t = re.sub(r'<style id="mobile-css">.*?</style>', lambda m: MOBILE, t, count=1, flags=re.S)
        else:
            t = t.replace("</head>", MOBILE + "\n</head>", 1)
        t, nid = study_links.link_ids(t, REPO / subj, ' class="qlink" target="_blank"')
        new = t.replace("\n", eol)
        if new != raw and not check:
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(new)
        print(f"{p.name}：{len(ls)} 個連結，新增題號連結 {nid}" + ("（無變動）" if new == raw else "（待更新）" if check else "，已更新"))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--check"]
    if len(a) != 1:
        sys.exit(__doc__)
    main(a[0], "--check" in sys.argv)
