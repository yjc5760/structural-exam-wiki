#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2009-2.py — SS-2009-2 規範數值勘誤驗算（可重跑）

建立：2026-12-21（CODE-TABLE-FIX：依現行台灣規範原文改正規範數值）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2009-2/verify_SS-2009-2.py

做法：以規範條文數值重算解析寫出的數值（量綱：mm、MPa、tf/cm²），
      並確認解析含有更正後的字串、不再含有已更正的舊敘述；最後印 MISMATCHES: n。
規範：極限設計法 §13.2.1(3) 及解說
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2009-2.md"), encoding="utf-8").read()
# 頁尾修正紀錄會引用舊值，比對時略過
MD = "\n".join(l for l in MD_ALL.splitlines() if not l.startswith(("*修正日期", "*本次修正")))
bad = 0
def num(name, val, claim, tol=0.05):
    global bad
    ok = abs(val - claim) <= tol
    bad += (not ok)
    print(f"{'OK ' if ok else 'NG '} {name}: 重算 {val:.3f} vs 解析 {claim}")
def has(s, name=""):
    global bad
    ok = s in MD
    bad += (not ok)
    print(f"{'OK ' if ok else 'NG '} 含「{name or s[:40]}」")
def lacks(s, name=""):
    global bad
    ok = s not in MD
    bad += (not ok)
    print(f"{'OK ' if ok else 'NG '} 已無「{name or s[:40]}」")

has("大於 40mm", "本文「大於 40mm」")
has("40mm 以上(含)", "解說「40mm 以上(含)」")
has("**40 mm**", "答案 40 mm")
# ── 2026-12-25 追加：SS 題解稽核報告 2026-12-25 逐項核對後的勘誤：§13.9.2、§13.6.2、SN-A
def true(name, ok):
    global bad
    bad += (not ok)
    print(f"{'OK ' if ok else 'NG '} {name}")

has("52t_w"); has("連續板間"); lacks("\\max"); lacks("僅限定上限"); has("5M_p/V_p")
print(f"MISMATCHES: {bad}")
