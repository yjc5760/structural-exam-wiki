"""lecture-SM-U1-4 圖解用數值；全部與現行題解 assert 對帳。"""
import math
GW = 9.81
def close(a, b, tol): assert abs(a - b) <= tol, (a, b)
N = {}
# ---- SM-2021-1 湧泉壓力（深度 3、6、9 m）
s = (18*1 + 20*2, 58 + 19*3, 58 + 19*6); u = (2*GW, 6*GW, 10*GW); us = (2*GW, 5*GW, 8*GW)
N['21_1'] = dict(z=(3, 6, 9), s=s, u=u, us=us, e=tuple(a - b for a, b in zip(s, u)), es=tuple(a - b for a, b in zip(s, us)))
for a, b in zip(N['21_1']['e'], (38.38, 56.14, 73.90)): close(a, b, 0.01)
close(5e-7*2/6, 1.67e-7, 1e-9)
# ---- SM-2009-3 受壓砂層
gc = (2.667 + 0.8)/1.8*GW; gs = (2.65 + 0.185*2.65)/(1 + 0.185*2.65)*GW
close(gc, 18.89, 0.01); close(gs, 20.67, 0.02)
N['09_3'] = dict(s=(56.67, 98.01, 139.35), u=(39.24, 58.86, 78.48), e=(17.43, 39.15, 60.87))
# ---- SM-2020-1 毛細
gd = 2.65/1.5*GW; gm = (2.65 + .25)/1.5*GW; e3 = .42*2.71; g3 = (2.71 + e3)/(1 + e3)*GW
gd, gm, g3 = round(gd, 2), round(gm, 2), 17.66; sB = round(2.1*gd, 2); sC = round(sB + .9*gm, 2); sD = round(sC + 1.9*g3, 2)
N['20_1'] = dict(g=(gd, gm, g3), s=(0, sB, sC, sD), uB=-.5*GW*.9, uD=round(1.9*GW, 2))
close(sB + 4.41, 40.80, 0.02); close(sC, 53.46, 0.02); close(sD - 1.9*GW, 68.37, 0.03)
# ---- SM-2026-3 水位升到地表
e = .24*2.68/.7; gt = (2.68 + .7*e)/(1 + e)*GW; gsat = (2.68 + e)/(1 + e)*GW
N['26_3'] = dict(s=(2*gt, 2*gsat), u=(0, 2*GW), e=(2*gt, 2*gsat - 2*GW))
close(N['26_3']['e'][0], 33.98, 0.02); close(N['26_3']['e'][1], 17.18, 0.02)
# ---- Boussinesq
def Icorner(m, n):
    V = m*m + n*n + 1; V1 = (m*n)**2; r = 2*m*n*math.sqrt(V)
    a = math.atan(r/(V - V1)); a += math.pi if V - V1 < 0 else 0
    return (r/(V + V1)*(V + 1)/V + a)/(4*math.pi)
close(Icorner(1, 1), .1752, 1e-4); close(Icorner(1, 2), .1999, 1e-4)
close(200*(2*Icorner(1, 1) + Icorner(2, 1)), 110.06, 0.02)
close(Icorner(1e3, 1e3), .25, 1e-4)
def newmark_radii(): return [math.sqrt((1 - i/10)**(-2/3) - 1) for i in range(1, 10)]
def newmark_count(z=40.0, n=80):
    """T 形面積（A 為原點）落在影響圖上的格數：每格以面積等分的子格取樣。"""
    inside = lambda x, y: (0 <= x <= 40 and 0 <= y <= 40) or (-40 <= x <= 80 and -40 <= y < 0)
    tot = 0.0
    for ring in range(10):
        for sec in range(20):
            hit = 0
            for a in range(n//8):
                I = (ring + (a + .5)/(n//8))/10; r = z*math.sqrt((1 - I)**(-2/3) - 1)
                for b in range(n//8):
                    t = 2*math.pi*(sec + (b + .5)/(n//8))/20
                    hit += inside(r*math.cos(t), r*math.sin(t))
            tot += hit/(n//8)**2
    return tot
N['nm'] = newmark_count(); close(N['nm']*200*.005, 110.06, 1.5)
# ---- SM-2004-2 Mohr
C_ = 26/6; R_ = math.hypot(2 - C_, 2); close(C_, 4.333, .001); close(R_, 3.073, .001); close(math.hypot(5 - C_, 3), R_, 1e-9)
t = math.radians(20); k = -2*((2 - C_)*math.cos(t) + (-2)*math.sin(t)); P = (2 + k*math.cos(t), -2 + k*math.sin(t))
close(P[0], C_ + R_, .01); close(P[1], 0, .05)
N['04_2'] = dict(C=C_, R=R_, P=P)
if __name__ == '__main__':
    print('ok', N['nm'], P, N['21_1'], [round(Icorner(b, b)*4, 3) for b in (.5, 1, 2)])
