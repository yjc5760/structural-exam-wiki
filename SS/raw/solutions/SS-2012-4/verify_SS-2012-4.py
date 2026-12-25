#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2012-4.py — SS-2012-4 勘誤驗算（可重跑）

建立：2026-12-25（承壓孔數、孔寬、塊狀剪力）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2012-4/verify_SS-2012-4.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：極限設計規範 §4.2、表 10.3-5、§10.3.9、§10.3.12、§10.4
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2012-4.md"), encoding="utf-8").read()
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

V, d, Fu, Fy, h, w = 180e3, 20.0, 400.0, 248.0, 180.0, 80.0
Ab = math.pi*d*d/4; b = .75*330*Ab/1e3; num("單顆螺栓 kN", b, 77.75, .01); n = math.ceil(180/b); true("n = 3", n == 3)
dh, dn, Le, s = d+1.5, d+3, 30.0, 60.0
e, i = min(1.2*(Le-dh/2)*Fu, 2.4*d*Fu), min(1.2*(s-dh)*Fu, 2.4*d*Fu)
num("邊緣孔", e, 9240, .1); num("內部孔", i, 18480, .1); br = .75*(e+2*i); num("承壓", br, 34650, .1); num("t 承壓", V/br, 5.19, .006)
rp = .75*.6*Fu*(h-3*dn); num("斷裂", rp, 19980, .1); num("t 斷裂", V/rp, 9.01, .005)
y = .9*.6*Fy*h; num("降伏", y, 24106, .5); num("t 降伏", V/y, 7.47, .005)
nv, nt = 150-2.5*dn, 40-.5*dn; num("Anv", nv, 92.5, .01); num("Ant", nt, 28.5, .01)
R = .6*Fu*nv+Fy*40 if .6*Fu*nv > Fu*nt else .6*Fy*150+Fu*nt; R = min(R, .6*Fu*nv+Fu*nt); num("塊剪 Rn", R, 32120, .1); num("t 塊剪", V/(.75*R), 7.47, .005)
true("t = 10 mm 全部足夠", min(3*b, br/100, rp/100, y/100, .75*R/100) >= 180)
lacks("27{,}360"); lacks("8.77"); lacks("114t"); lacks("簡單接頭（Simple"); has("抗彎接頭"); has("34{,}650")
print(f"MISMATCHES: {bad}")
