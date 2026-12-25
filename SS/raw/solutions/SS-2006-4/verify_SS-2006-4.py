#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2006-4.py — SS-2006-4 勘誤驗算（可重跑）

建立：2026-12-25（腹板高厚比上限與張力場適用條件改依本國規範）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2006-4/verify_SS-2006-4.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：極限設計規範 §7.3.2、§7.4、§7.6 式 (7.6-1)(7.6-2)(7.6-18)～(7.6-21)
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2006-4.md"), encoding="utf-8").read()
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

num("530/√2.5", 530/2.5**0.5, 335, 0.5); num("985/√(2.5×3.66)", 985/math.sqrt(2.5*(2.5+1.16)), 326, 0.6)
num("[260/150]²", (260/150)**2, 3.0, 0.01)
# Cv 兩段在 60√(kv/F) 處連續（規範取整）
k = 5/2.5; num("Cv 接點", 50/60, 3100*k/(60**2*k), 0.03)
# AISC 英制 14000/√[Fy(Fy+16.5)]（ksi）換算後與 985 式一致
F = 2.5/0.070307; num("AISC a/h>1.5", 14000/math.sqrt(F*(F+16.5)), 326, 3)
lacks("14{,}000"); lacks("322"); lacks("壓力斜撐"); lacks("h/b_f > 3$ 或"); has("混合梁"); has("垂直壓桿")
print(f"MISMATCHES: {bad}")
