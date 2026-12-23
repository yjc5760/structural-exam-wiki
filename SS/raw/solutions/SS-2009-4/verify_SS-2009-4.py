#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2009-4.py — SS-2009-4 規範數值勘誤驗算（可重跑）

建立：2026-12-21（CODE-TABLE-FIX：依現行台灣規範原文改正規範數值）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2009-4/verify_SS-2009-4.py

做法：以規範條文數值重算解析寫出的數值（量綱：mm、MPa、tf/cm²），
      並確認解析含有更正後的字串、不再含有已更正的舊敘述；最後印 MISMATCHES: n。
規範：極限設計法 §10.3.11；容許應力法 §10.3.9
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2009-4.md"), encoding="utf-8").read()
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

DB = 25.0
num("3d (mm)", 3*DB, 75)
num("8/3 d (mm)", 8/3*DB, 66.7)
has("不得小於 3 倍螺栓之標稱直徑", "§10.3.11 原文")
has("極限設計法 §10.3.11", "主答出處")
lacks("台灣規範強制的一般下限", "舊：8/3 d 為台灣規範強制下限")
lacks("題目所問之答案", "舊：8/3 d 為本題答案")
has("\\dfrac{2P}{F_u t} + \\dfrac{d}{2}", "式 (10.3-2) 原文係數 2")
lacks("\\dfrac{P}{F_u t}", "舊：式 (10.3-2) 漏係數 2")
lacks("梁翼板銲接（CJP） |", "舊：L1 翼板銲接")
print(f"MISMATCHES: {bad}")
