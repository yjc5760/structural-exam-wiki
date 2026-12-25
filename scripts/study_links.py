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


def link_ids(html, root, attrs=""):
    """正文裡的純文字題號 → problems-view 連結；題目頁不存在就不連。回傳 (新 HTML, 連結數)。可重複執行"""
    pv, n = Path(root) / "study/problems-view", [0]
    have = {p.stem for p in pv.glob("*.html")}

    def one(m):
        if m.group(1) not in have:
            return m.group(0)
        n[0] += 1
        return f'<a{attrs} href="problems-view/{m.group(1)}.html">{m.group(1)}</a>'
    out, at = [], 0
    for m in _SKIP.finditer(html):
        out += [_ID.sub(one, html[at:m.start()]), m.group(0)]
        at = m.end()
    out.append(_ID.sub(one, html[at:]))
    return "".join(out), n[0]
