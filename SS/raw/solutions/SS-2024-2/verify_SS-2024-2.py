#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2024-2.py — SS-2024-2 勘誤驗算（可重跑）

建立：2026-12-25（依 SS 題解稽核報告逐項核對後更正）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2024-2/verify_SS-2024-2.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：鋼結構極限設計法規範及解說（99 年版） §10.2.2、§10.2.4、§10.5
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2024-2.md"), encoding="utf-8").read()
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

bm = min(0.9*0.6*2.3, 0.75*0.6*3.1)
num("管壁母材剪力", bm, 1.242, 0.001)
num("接合強度", bm*218.4, 271.3, 0.1)
num("相等銲腳 mm", bm/1.565*10, 7.9, 0.05)
num("淨斷面斷裂", 0.75*3.1*(1 - 1/math.pi)*(82.6 - 8.8), 117.0, 0.1)
has("271.3"); lacks("273.5"); lacks("8.9\\ \\text{mm}")
print(f"MISMATCHES: {bad}")
