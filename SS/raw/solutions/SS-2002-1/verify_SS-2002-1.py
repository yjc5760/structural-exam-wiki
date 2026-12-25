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
def true(name, ok):
    global bad
    bad += (not ok)
    print(f"{'OK ' if ok else 'NG '} {name}")
# ── 2026-12-25 追加：(一) 剪力流方向
bf, tf, d, tw = 40.0, 2.1, 40.0, 1.3
Iy = 2*tf*bf**3/12
n = 4000; dx = bf/n
q = [tf/2*((bf/2)**2 - (-bf/2+(k+.5)*dx)**2)/Iy for k in range(n)]
num("兩翼板合力／Vx", 2*sum(q)*dx, 1.0, 1e-4)
num("qmax 比", max(q)/(tf*bf**2/(8*Iy)), 1.0, 1e-4)
true("全寬同號", min(q) >= 0)
num("2bf·tf", 2*bf*tf, 168); num("d·tw", d*tw, 52)
lacks("向中央匯聚"); lacks("薄板彎曲行為"); lacks("向中心匯聚**"); has("全寬同向")
print(f"MISMATCHES: {bad}")
