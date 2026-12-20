#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2002-1.py — SS-2002-1 規範數值勘誤驗算（可重跑）

建立：2026-12-21（CODE-TABLE-FIX：依現行台灣規範原文改正規範數值）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2002-1/verify_SS-2002-1.py

做法：以規範條文數值重算解析寫出的數值（量綱：mm、MPa、tf/cm²），
      並確認解析含有更正後的字串、不再含有已更正的舊敘述；最後印 MISMATCHES: n。
規範：鋼結構施工規範 表 4.4-1、表 4.4-2
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2002-1.md"), encoding="utf-8").read()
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

# 表 4.4-2 低氫系銲條烘乾：EXXXX 260~430°C 2 h；EXXXX-X 370~430°C 1 h；保持 120°C
has("260\\sim430°C$、2 小時", "EXXXX 260~430°C、2 h")
has("370\\sim430°C$、1 小時", "EXXXX-X 370~430°C、1 h")
has("$120°C$", "保持 120°C")
lacks("300\\sim400°C", "舊值 300~400°C")
print(f"MISMATCHES: {bad}")
