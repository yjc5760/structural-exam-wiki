#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SA-U2-2 單元總覽上線後，題目頁頁首與來源追蹤腳本的一次性修正（2026-12-23；可重複執行，以位元組處理、換行不變）。

1. 主分類 SA-U2-2 的題目頁：空的按鈕列放「U2-2 單元總覽」與「從這裡開始」，說明改為「目前只有單元總覽」
2. 全部題目頁的來源追蹤腳本：單元名稱表補 U2-2、U3-2；還沒有觀念講義的單元不產生講義按鈕
主分類 U2-5、U3-1 的三頁由 scripts/render_problem_view.py --fix-header 處理。
"""
import json
from pathlib import Path

SA = Path(__file__).resolve().parents[2]
idx = json.loads((SA / "raw/json/question_index.json").read_text(encoding="utf-8"))["questions"]
u22 = {q["moduleId"] for q in idx if q["primaryTopicId"] == "SA-U2-2"}
BTN = ('<div class="hbtns"><a class="b-study" href="../unit-SA-U2-2.html">🧭 U2-2 單元總覽</a>'
       '<a class="b-lect" href="../../start.html">🏠 從這裡開始</a></div>'
       '<p class="nomat">SA-U2-2 目前只有單元總覽，觀念講義等教材尚未製作。</p>').encode()
OLD_NOTE = '<p class="nomat">本題主分類 SA-U2-2 目前尚無教材，故不提供教材按鈕。</p>'.encode()
NAMES_OLD = '"SA-U2-3": "靜不定結構之傾角變位法"'.encode()
NAMES_NEW = '"SA-U2-2": "靜不定結構諧合變位", '.encode() + NAMES_OLD
TAIL_OLD = '"SA-U2-4": "靜不定結構之矩陣分析法"}'.encode()
TAIL_NEW = '"SA-U2-4": "靜不定結構之矩陣分析法", "SA-U3-2": "建築結構系統分析"}'.encode()
LECT_OLD = b"""    '<a class="b-lect" href="../lecture-'+u+"""
LECT_NEW = b"""    (u==='SA-U2-2'?'':'<a class="b-lect" href="../lecture-'+u+"""
n = 0
for p in sorted((SA / "study/problems-view").glob("*.html")):
    b = new = p.read_bytes()
    if p.stem in u22:
        new = new.replace(b'<div class="hbtns"></div>' + OLD_NOTE, BTN).replace(b'<div class="hbtns"></div>', BTN)
    if b'"SA-U2-2": "' not in new:
        new = new.replace(NAMES_OLD, NAMES_NEW)
    new = new.replace(TAIL_OLD, TAIL_NEW)
    if LECT_NEW not in new:
        i = new.find(LECT_OLD)
        if i >= 0:
            j = new.index(b"</a>';", i)
            new = new[:i] + LECT_NEW + new[i + len(LECT_OLD):j] + b"</a>');" + new[j + 6:]
    if new != b:
        p.write_bytes(new)
        n += 1
print(f"更新 {n} 頁")
