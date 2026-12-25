#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2005-4.py — SS-2005-4 勘誤驗算（可重跑）

建立：2026-12-25（依 SS 題解稽核報告逐項核對後更正）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2005-4/verify_SS-2005-4.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：鋼結構極限設計法規範及解說（99 年版） 表 4.5-1、§7.2.5
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2005-4.md"), encoding="utf-8").read()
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

num("塑性設計斷面 λpd = 14/√2.5", 14/math.sqrt(2.5), 8.85, 0.01)
num("結實斷面 λp = 16/√2.5", 16/math.sqrt(2.5), 10.12, 0.01)
true("stem 10 介於兩者", 14/math.sqrt(2.5) < 10 <= 16/math.sqrt(2.5))
has("5.40")
print(f"MISMATCHES: {bad}")
