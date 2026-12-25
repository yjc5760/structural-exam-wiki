#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2020-1.py — SS-2020-1 勘誤驗算（可重跑）

建立：2026-12-25（SS 題解稽核報告 2026-12-25 逐項核對後的勘誤）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2020-1/verify_SS-2020-1.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：鋼結構極限設計法規範（99 年版）§13.6.1 及解說
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2020-1.md"), encoding="utf-8").read()
# 頁尾修正紀錄會引用舊值，比對時略過
MD = "\n".join(l for l in MD_ALL.splitlines() if not l.startswith(("*修正日期", "*本次修正")))
bad = 0
def num(name, val, claim, tol=0.05):
    global bad
    ok = abs(val - claim) <= tol
    bad += (not ok)
    print(f"{'OK ' if ok else 'NG '} {name}: 重算 {val:.4g} vs 解析 {claim}")
def true(name, ok):
    global bad
    bad += (not ok)
    print(f"{'OK ' if ok else 'NG '} {name}")
def has(s, name=""):
    true(f"含「{name or s[:40]}」", s in MD)
def lacks(s, name=""):
    true(f"已無「{name or s[:40]}」", s not in MD)

# 不計重力：Mf = Mpr + Vp a，Vp = 2Mpr/(L-2a) 應等於 Mpr L/(L-2a)
L,a,Mpr=8.0,.5,1.0; Vp=2*Mpr/(L-2*a); num("Mf 兩式一致",Mpr+Vp*a,Mpr*L/(L-2*a),1e-9)
has("M_f = M_{pr} + V_p"); has("§13.6.1-1.c"); lacks("Chapter 6"); lacks("{R_y} \\cdot"); has("平面圖")
print(f"MISMATCHES: {bad}")
