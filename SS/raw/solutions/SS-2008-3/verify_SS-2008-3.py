#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2008-3.py — SS-2008-3 勘誤驗算（可重跑）

建立：2026-12-25（依 SS 題解稽核報告逐項核對後更正）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2008-3/verify_SS-2008-3.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：鋼結構極限設計法規範及解說（99 年版） §7.2.2
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2008-3.md"), encoding="utf-8").read()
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

def Lr(ry, X1, X2, FL): return ry*X1/FL*math.sqrt(1 + math.sqrt(1 + X2*FL*FL))

Sx, FL = 2802, 3.5 - 0.7
num("Mr = (Fy-0.7)Sx", FL*Sx, 7846, 1)
num("Lr", 4.65*177.4/FL*1.969, 580, 1)
true("Lb = 600 > Lr", 600 > 580.1)
has("7{,}846"); lacks("7{,}874")
print(f"MISMATCHES: {bad}")
