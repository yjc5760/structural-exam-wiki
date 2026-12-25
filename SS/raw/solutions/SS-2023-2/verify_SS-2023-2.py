#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2023-2.py — SS-2023-2 勘誤驗算（可重跑）

建立：2026-12-25（SS 題解稽核報告 2026-12-25 逐項核對後的勘誤）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2023-2/verify_SS-2023-2.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：鋼結構容許應力設計法規範（99 年版）§6.3
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2023-2.md"), encoding="utf-8").read()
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

v=2*math.pi**2*2040; num("2π²E",v,40268,1); num("Cc²",v/3.5,11505,1); Cc=math.sqrt(v/3.5); num("Cc",Cc,107.3); num("L 交界 cm",Cc*7.4,794,1)
lacks("107.5"); lacks("795.5"); lacks("7.95 m"); lacks("11548"); has("7.94 m")
print(f"MISMATCHES: {bad}")
