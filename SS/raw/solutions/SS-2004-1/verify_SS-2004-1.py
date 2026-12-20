#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2004-1.py — SS-2004-1 規範數值勘誤驗算（可重跑）

建立：2026-12-21（CODE-TABLE-FIX：依現行台灣規範原文改正規範數值）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2004-1/verify_SS-2004-1.py

做法：以規範條文數值重算解析寫出的數值（量綱：mm、MPa、tf/cm²），
      並確認解析含有更正後的字串、不再含有已更正的舊敘述；最後印 MISMATCHES: n。
規範：鋼結構施工規範 §5.3.1 及其解說
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2004-1.md"), encoding="utf-8").read()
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

# F10T：Fu = 1000 MPa、降伏比約 0.9 → Fy ≈ 900；0.7Fu = 700 = 0.78 Fy
FU, FY = 1000.0, 900.0
num("0.7Fu (MPa)", 0.7*FU, 700)
num("0.7Fu/Fy (%)", 100*0.7*FU/FY, 78, tol=0.5)
has("如超出時應補銲，經檢測合格後重新鑽孔", "§5.3.1 超出應補銲")
has("其預拉力已超過其降伏拉力", "§5.3.1 解說原文")
lacks("該孔不得使用", "舊：該孔不得使用")
lacks("本身仍在彈性段", "舊：0.7Fu 本身仍在彈性段")
print(f"MISMATCHES: {bad}")
