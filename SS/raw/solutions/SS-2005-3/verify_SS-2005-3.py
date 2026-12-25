#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2005-3.py — SS-2005-3 勘誤驗算（可重跑）

建立：2026-12-25（SS 題解稽核報告 2026-12-25 逐項核對後的勘誤）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2005-3/verify_SS-2005-3.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：銲道群彈性法（向量疊加，考卷 A-A 斷面圖 P 在中心線左側 14 cm）；容許應力設計法
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2005-3.md"), encoding="utf-8").read()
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

t1,t2=.707,.707*1.2
W=[(t1,30,'z',15,0),(t1,30,'z',13.2,0)]+[(t2,20,'y',0,z) for z in (15,-15,13.2,-13.2)]
A=sum(t*L for t,L,*_ in W); yb=sum(t*L*y for t,L,d,y,z in W)/A
Iz=sum(t*L*(y-yb)**2+(t*L**3/12 if d=='y' else 0) for t,L,d,y,z in W)
Iy=sum(t*L*z*z+(t*L**3/12 if d=='z' else 0) for t,L,d,y,z in W); J=Iz+Iy
zP=-14.0
def fr(y,z):
    # 外力對形心之扭矩（z 向右、y 向上；P 向下作用於 zP）：T = zP*(-1)
    T=zP*(-1.0); r=y-yb
    fz,fy=-T*r/J, T*z/J-1/A       # 向下為負
    fn=50*r/Iz
    return math.sqrt(fn*fn+fy*fy+fz*fz), fy
same,opp=fr(-10,-15),fr(-10,15)
num("P 同側 fr/P",same[0],0.1049,.0002); num("另一側 fr/P",opp[0],0.1034,.0002); num("同側 fv/P",abs(same[1]),0.01774,.0001)
true("同側較大（控制）",same[0]>opp[0]); num("P",1.47/same[0],14.0,.05)
num("雙面銲合計 tf/cm",2*1.47*t2,2.49,.01); num("0.60Fy t",.6*2.5*1.8,2.70,.001)
has("(y, z) = (-10, -15)"); lacks("z = 15)$")
print(f"MISMATCHES: {bad}")
