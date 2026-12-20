#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2015-2.py — SS-2015-2 規範數值勘誤驗算（可重跑）

建立：2026-12-21（CODE-TABLE-FIX：依現行台灣規範原文改正規範數值）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2015-2/verify_SS-2015-2.py

做法：以規範條文數值重算解析寫出的數值（量綱：mm、MPa、tf/cm²），
      並確認解析含有更正後的字串、不再含有已更正的舊敘述；最後印 MISMATCHES: n。
規範：極限設計法 §10.2.2（最大銲腳）、表 10.2-4
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2015-2.md"), encoding="utf-8").read()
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

T = 16.0
num("最大銲腳 t−1.5 (mm)", T - 1.5, 14.5)
num("最小銲腳 12<t≤19 (mm)", 6.0, 6)
has("t - 1.5 = 14.5", "w ≤ t − 1.5 = 14.5")
has("8 ≤ 14.5", "8 ≤ 14.5")
lacks("t - 2 = 14", "舊：t − 2 = 14")
print(f"MISMATCHES: {bad}")
