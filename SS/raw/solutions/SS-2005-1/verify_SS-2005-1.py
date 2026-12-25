#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2005-1.py — SS-2005-1 勘誤驗算（可重跑）

建立：2026-12-25（淨斷面孔寬 +1.5 mm、承壓式）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2005-1/verify_SS-2005-1.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：極限設計規範 §4.2、§4.3、§10.3.9、§10.4
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2005-1.md"), encoding="utf-8").read()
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

Fy, Fu, t, dh = 2.5, 4.1, 2.0, 2.35; dn = dh+.15; Ag = 76.0
An = Ag-2*dn*t; num("An", An, 66.0, 1e-6); num("NSF", .75*Fu*.85*An, 172.5); num("GSY", .9*Fy*Ag, 171.0)
def bs(ns, w, holes):
    gv, nv, gt, nt = ns*40, ns*(20-2.5*dn)*t, w*t, (w-holes*dn)*t
    r = .6*Fy*gv+Fu*nt if Fu*nt >= .6*Fu*nv else .6*Fu*nv+Fy*gt
    return .75*min(r, .6*Fu*nv+Fu*nt), .75*(min(.6*Fu*nv, .6*Fy*gv)+Fu*nt)
num("BSR 6 栓", bs(1, 12.5, 1.5)[0], 98.8); num("A", 2*bs(1, 5, .5)[0], 139.0); num("A 單式", bs(1, 5, .5)[1], 68.1); num("B", 2*bs(1, 7.5, .5)[0], 157.7); num("C", bs(2, 7.5, 1)[0], 129.6); num("C 單式", bs(2, 7.5, 1)[1], 120.8)
bolt = .75*4.2*math.pi*2.2**2/4*6; num("螺栓剪力", bolt, 71.8)
rb = lambda lc: min(1.2*lc, 2.4*2.2)*t*Fu
num("承壓", .75*(2*rb(5-dh/2)+4*rb(7.5-dh)), 186.3, .06); num("考卷承壓", .75*6*2.4*2.2*t*Fu, 194.8, .06)
num("AISC NSF", .75*Fu*(1-5.737/15)*An, 125.3, .06)
lacks("174.1"); lacks("100.2"); lacks("28.25"); lacks("17.95"); has("71.8"); has("2.50")
print(f"MISMATCHES: {bad}")
