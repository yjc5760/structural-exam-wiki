#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2003-1.py — SS-2003-1 規範數值勘誤驗算（可重跑）

建立：2026-12-21（CODE-TABLE-FIX：依現行台灣規範原文改正規範數值）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2003-1/verify_SS-2003-1.py

做法：以規範條文數值重算解析寫出的數值（量綱：mm、MPa、tf/cm²），
      並確認解析含有更正後的字串、不再含有已更正的舊敘述；最後印 MISMATCHES: n。
規範：極限設計法 表 4.5-1（梁翼板 λr）；容許應力法 表 4.5-1
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2003-1.md"), encoding="utf-8").read()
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

# 極限設計法 λr = 0.83*sqrt(E/(Fy-Fr))，E = 2040 tf/cm² → 係數 ≈ 37.5，條文取 37
E = 2040.0
num("λr 係數 0.83√E", 0.83*math.sqrt(E), 37.0, tol=0.6)
num("λp 係數 0.38√E", 0.38*math.sqrt(E), 17.0, tol=0.2)
has("\\lambda_r = 37/\\sqrt{F_y - F_r}", "λr = 37/√(Fy−Fr)")
has("F_r = 0.7", "Fr = 0.7")
lacks("\\lambda_p = 17/\\sqrt{F_y}$、$\\lambda_r = 25/\\sqrt{F_y}$，", "舊例 λr = 25/√Fy 與 LRFD 並列")
print(f"MISMATCHES: {bad}")
