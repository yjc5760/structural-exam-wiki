#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2021-3.py — SS-2021-3 勘誤驗算（可重跑）

建立：2026-12-25（側撐間距 170ry/Fy、補 Lpd、虛功法座標）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2021-3/verify_SS-2021-3.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：極限設計規範 13.6.7、7.2.4 式 (7.2-13)、7.2.1；塑性機構以數值求極小
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2021-3.md"), encoding="utf-8").read()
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

Fy, ry, L, Mp = 3.5, 7.03, 1200.0, 3.5*(30*2.5*67.5+1.2*65**2/4)
num("Mp", Mp/100, 221.6)
Lp = 80*ry/Fy**0.5; num("Lp", Lp, 300.6); num("170ry/Fy", 170*ry/Fy, 341.5, 0.1); num("500x500 170ry/Fy", 170*13.2/Fy, 641, 0.5)
num("500x500 Lpd（−1）", 100*13.2/Fy, 377, 0.5)
# 虛功：x 自 B 端
w = lambda x: 2*Mp*(L+x)/(L*x*(L-x))
xs = [L*i/200000 for i in range(20000, 180000)]
xm = min(xs, key=w); num("x/L", xm/L, 0.414, 0.001); num("wu 係數", w(xm)*L*L/Mp, 11.66, 0.01)
wu = w(xm)*100/1000*10/10; wu = w(xm)          # tf/cm
num("wu t/m", wu*100, 17.94, 0.01)
RB = (wu*L*L/2 - Mp)/L
M = lambda xa: (RB*(L-xa) - wu*(L-xa)**2/2)/100      # 距 A (cm) → t·m，正彎矩為正
for xa, c in ((300,76.1),(500,184.7),(600,212.1),(700,221.6),(900,186.7),(0,-221.6)): num(f"M({xa/100:.0f} m)", M(xa), c, 0.2)
Lpd = lambda r: (250+150*r)*ry/Fy
num("6–9 m 段 M1/M2", -M(900)/M(600), -0.88, 0.005); num("Lpd", Lpd(-M(900)/M(600)), 237, 0.6); num("Lpd（−1）", Lpd(-1), 200.9)
true("每 300 cm 不符 Lpd", Lpd(-M(900)/M(600)) < 300)
num("0–3 m", Lpd(M(300)/-M(0)), 605, 1.5); num("5–7 比", -M(500)/M(700), -0.83, 0.006); num("5–7 Lpd", Lpd(-M(500)/M(700)), 251, 1); num("7–9 比", -M(900)/M(700), -0.84, 0.006); num("7–9 Lpd", Lpd(-M(900)/M(700)), 249, 1)
true("3,5,7,9 m 配置全部合格", 200 <= Lpd(-1) and 300 <= Lp and 300 <= 170*ry/Fy)
lacks("639"); lacks("1,200 cm"); lacks(r"170r_y/\sqrt{F_y}"); lacks("2L - x"); has("3、5、7、9 m")
print(f"MISMATCHES: {bad}")
