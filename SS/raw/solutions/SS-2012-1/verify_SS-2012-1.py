#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2012-1.py — SS-2012-1 勘誤驗算（可重跑）

建立：2026-12-25（C_b 主線改用我國現行極限 §7.2.2）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2012-1/verify_SS-2012-1.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：鋼結構極限設計法規範及解說（99 年版）§7.2.2、附錄 3
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2012-1.md"), encoding="utf-8").read()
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

Mp, Mr = 350*2572769/1e6, 281*2343350/1e6
base = Mp - (Mp - Mr)*(10 - 4.5)/(11.7 - 4.5)
FLB = Mp - (Mp - Mr)*(368/36 - 9.19)/(22.3 - 9.19)
def WL(Cb):
    phi = 0.9*min(min(Cb*base, Mp), FLB)
    return phi, (phi*8/100 - 1.2*5.8)/1.6
num("Mp", Mp, 900.47, 0.01); num("Mr", Mr, 658.48, 0.01)
num("Mn(LTB)", base, 715.62, 0.02); num("φMn(FLB)", 0.9*FLB, 793.3, 0.1)
num("φMn（主答 Cb=1.0）", WL(1.0)[0], 644.1, 0.1); num("WL（主答）", WL(1.0)[1], 27.9, 0.06)
num("φMn（考卷式）", WL(12.5/11)[0], 731.7, 0.3); num("WL（考卷式）", WL(12.5/11)[1], 32.2, 0.06)
has("27.9"); has("C_b = 1.0}")
print(f"MISMATCHES: {bad}")
