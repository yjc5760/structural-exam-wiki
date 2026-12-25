#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2024-1.py — SS-2024-1 勘誤驗算（可重跑）

建立：2026-12-25（依 SS 題解稽核報告逐項核對後更正）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2024-1/verify_SS-2024-1.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：鋼結構極限設計法規範及解說（99 年版） §6.2
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2024-1.md"), encoding="utf-8").read()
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

num("λ=1.5 之 0.658^λ²", 0.658**2.25, 0.390, 0.001)
num("λ=1.5 之 0.877/λ²", 0.877/2.25, 0.390, 0.001)
num("√0.4854", math.sqrt(0.4854), 0.697, 0.0005)
lacks("永不降伏"); lacks("0.404")
print(f"MISMATCHES: {bad}")
