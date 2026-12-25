#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""五科共用：教材、解題影片、練習卷的連結來源，以及題號自動連結（2026-12-25 起）。

供 build_unit_page／build_frequency／build_flashcards／build_textbook／build_start／render_problem_view／
add_material_links 匯入，本身不執行。連結一律讀 XX/study/data/start-links.json（與起點頁同一份），檔案存在才回傳。
root 是科目資料夾（如 SS/）；回傳的站內路徑以 study/ 為基準。
"""
import json, re
from pathlib import Path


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


def link_ids(html, root, attrs=""):
    """正文裡的純文字題號 → problems-view 連結；題目頁不存在就不連。回傳 (新 HTML, 連結數)。可重複執行"""
    root = Path(root).resolve()
    pv, n, subj = root / "study/problems-view", [0], root.name
    have = {p.stem for p in pv.glob("*.html")}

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
        if subj in SHORT_ID:
            seg[0] = a
            t = _SHORT.sub(short, t)  # 完整題號的年份前面是「-」，不會被這條吃到
        return _ID.sub(full, t)

    seg, out, at = [0], [], 0
    for m in _SKIP.finditer(html):
        out += [one(at, m.start()), m.group(0)]
        at = m.end()
    out.append(one(at, len(html)))
    return "".join(out), n[0]
