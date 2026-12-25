#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2006-5.py — SS-2006-5 勘誤驗算（可重跑）

建立：2026-12-25（補兩張附圖、銲接符號與內隔板敘述）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2006-5/verify_SS-2006-5.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：極限設計規範 §13.6.1 第 4 款、§13.6.4；AWS A2.4 符號慣例
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2006-5.md"), encoding="utf-8").read()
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

true("圖 1 存在", os.path.exists(os.path.join(HERE,"figs","SS-2006-5-fig-1-detail.svg")))
true("圖 2 存在", os.path.exists(os.path.join(HERE,"figs","SS-2006-5-fig-2-failure.svg")))
# 柱壁條帶：中央受力時中央撓度最大 → 翼板應力往兩側緣集中
def strip(x, a):
    b = 1-a
    return b*b*x*x*(3*a-x*(3*a+b))/6 if x <= a else a*a*(1-x)**2*(3*b-(1-x)*(3*b+a))/6
num("固端板條中央撓度係數 192", 1/strip(.5,.5), 192, 0.01)
true("中央比四分點軟", strip(.5,.5) > strip(.25,.5))
has("電熱熔渣銲（ESW）"); has("實心小旗"); has("1.8F_{yb}t_{bf}b_f")
lacks("永久背墊板"); lacks("柱壁留置銲接孔"); lacks("工地銲符號（旗子或○）"); lacks("通心型隔板（台灣最常用）")
print(f"MISMATCHES: {bad}")
