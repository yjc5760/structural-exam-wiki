#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2005-1.py — RC-2005-1 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；建築物混凝土結構設計規範 112 年版，Ec 依 §19.2.2.1(b)）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2005-1/verify_RC-2005-1.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2005-1.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2005-1.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2):
    """val 四捨五入到 nd 位要等於 claim，且 claim 字串確實出現在解析中。"""
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) * 1.02 + 1e-9
    found = claim in MD or claim.replace(",", "{,}") in MD
    bad += not (ok and found)
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


def same(name, a, b, tol=1e-6):
    """第二路徑交叉驗算：兩種算法相對差要小於 tol。"""
    global bad
    ok = abs(a - b) <= tol * max(abs(a), abs(b), 1e-30)
    bad += not ok
    rows.append((name + "（交叉）", a, f"{b:.6g}", "OK" if ok else "交叉不符", ""))


def solve(f, lo, hi):
    flo = f(lo)
    for _ in range(200):
        m = (lo + hi) / 2
        if (f(m) > 0) == (flo > 0):
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


FC, FY, ES, ECU = 280.0, 4200.0, 2.04e6, 0.003
H, BW, AB, PN = 60.0, 50.0, 5.067, 90e3
D1, D2, D3 = 7.0, 30.0, 53.0
A1 = A3 = 3 * AB; A2 = 2 * AB
EC = 12000 * math.sqrt(FC); EY = FY / ES; N = ES / EC
chk("Ec", EC, "200,798", 0); chk("n", N, "10.16"); chk("εy", EY, "0.002059", 6)


def fs(e): return max(-FY, min(FY, ES * e))


def pn(c):
    P = 0.85 * FC * 0.85 * c * BW
    for d, a in ((D1, A1), (D2, A2), (D3, A3)):
        e = ECU * (c - d) / c
        P += a * (fs(e) - (0.85 * FC if d < 0.85 * c else 0))
    return P


c = solve(lambda x: pn(x) - PN, 8, 30); a = 0.85 * c
chk("c", c, "14.90"); chk("a", a, "12.66")
qa = 0.85 * FC * 0.85 * BW; qb = A1 * (ECU * ES - 0.85 * FC) - (A2 + A3) * FY - PN; qc = -A1 * ECU * ES * D1
same("c 二次式", c, (-qb + math.sqrt(qb * qb - 4 * qa * qc)) / 2 / qa)
CC = 0.85 * FC * a * BW; CS = A1 * (fs(ECU * (c - D1) / c) - 0.85 * FC); T3 = A3 * FY
M = CC * (H / 2 - a / 2) + CS * (H / 2 - D1) + T3 * (D3 - H / 2)
chk("Mn", M / 1e5, "60.86")
phu = ECU / c; chk("φu×1e4", phu * 1e4, "2.014", 3)


def yforces(k, sub=True):
    ph = EY / (D3 - k)
    Cc = 0.5 * BW * k * k * EC * ph
    C1 = A1 * (ES - (EC if sub else 0)) * ph * (k - D1)
    return ph, Cc, C1, A2 * ES * ph * (D2 - k), A3 * FY


def bal(k, sub=True):
    _, Cc, C1, T2, T3_ = yforces(k, sub); return Cc + C1 - T2 - T3_ - PN


cy = solve(bal, 8, 45); ph, Cc, C1, T2, T3y = yforces(cy)
chk("cy", cy, "20.92"); chk("φy×1e5", ph * 1e5, "6.417", 3)
chk("Cc^y", Cc, "140,929", 0); chk("Cs1^y", C1, "24,966", 0); chk("Ts2^y", T2, "12,051", 0); chk("Ts3", T3y, "63,844", 0)
chk("εc", ph * cy, "0.00134", 5); chk("εs1", ph * (cy - D1), "0.000893", 6); chk("εs2", ph * (D2 - cy), "0.000583", 6)
# 第二路徑：平衡式乘 (d3-cy) 後是 cy 的二次式
A = 0.5 * BW * EC * EY; Bq = EY * (A1 * (ES - EC) + A2 * ES) + PN + A3 * FY
Cq = -EY * (A1 * (ES - EC) * D1 + A2 * ES * D2) - (PN + A3 * FY) * D3
same("cy 二次式", cy, (-Bq + math.sqrt(Bq * Bq - 4 * A * Cq)) / 2 / A)
chk("μφ", phu / ph, "3.14")
k0 = solve(lambda k: bal(k, False), 8, 45); chk("μφ 不扣混凝土", phu * (D3 - k0) / EY, "3.15")
# 舊式 15000 對照
EC = 15000 * math.sqrt(FC); k1 = solve(bal, 8, 45)
chk("舊 cy", k1, "19.48"); chk("舊 μφ", phu * (D3 - k1) / EY, "3.28")

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
