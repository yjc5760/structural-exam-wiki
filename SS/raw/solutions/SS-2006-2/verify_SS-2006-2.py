#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_SS-2006-2.py — SS-2006-2 數值與規範敘述驗算（可重跑）
建立：2026-12-23（落實檢查）。用法（知識庫根目錄）：python SS/raw/solutions/SS-2006-2/verify_SS-2006-2.py
規範：極限設計法 §10.4；施工規範 §4.4（第 82 頁第 9、10 款）。概念題，檢查規範敘述。
"""
import math, os
MD_ALL = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "SS-2006-2.md"), encoding="utf-8").read()
MD = "\n".join(l for l in MD_ALL.splitlines() if "修正日期" not in l)   # 修正紀錄會引用舊值，略過
bad = 0


def num(name, val, claim, tol):
    """claim 為解析裡的字串；重算值要相符，且字串要出現在解析中"""
    global bad
    ok = abs(val - float(claim.replace("{,}", "").replace(",", ""))) <= tol and claim in MD
    bad += not ok
    print("OK " if ok else "NG ", name, round(val, 4), claim)


def text(name, s, want=True):
    global bad
    ok = (s in MD) == want
    bad += not ok
    print("OK " if ok else "NG ", name)


text("㈣ 溼度 85%", "相對溼度高於 85%")
text("㈣ 氣體遮護銲風速 2 m/s", "**2 m/s**")
text("㈡ 第一式（FuAnt 大）", "R_n = 0.6 F_y A_{gv} + F_u A_{nt}")
text("㈡ 第二式（0.6FuAnv 大）", "R_n = 0.6 F_u A_{nv} + F_y A_{gt}")
text("㈢ FCAW", "Flux Cored Arc Welding")
text("L3：降伏用毛、斷裂用淨", "剪力面與拉力面都一樣")
text("舊：拉力面反之", "拉力面反之", want=False)
text("舊：表格仍寫 90%", "| 相對溼度 > 90%", want=False)
print(f"MISMATCHES: {bad}")
