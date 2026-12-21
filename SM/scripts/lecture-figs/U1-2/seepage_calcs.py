"""lecture-SM-U1-2 圖解用數值；全部與現行題解 assert 對帳。"""
import math
GW = 9.81
def close(a, b, tol): assert abs(a - b) <= tol, (a, b)
N = {}
# ---- SM-2011-2 圍堰傾斜滲流（z 由參考位置起算）
L_bd = 3/0.8; i = 2/L_bd; hc = 8 - i*2/0.8
N['11_2'] = dict(z=dict(a=8, b=0, c=2, d=3, e=5), h=dict(a=8, b=8, c=hc, d=6, e=6), L=L_bd, i=i)
close(i, .533, .001); close(hc, 6.667, .001); close(5e-5*i*4*86400, 9.22, .01)
# ---- SM-2022-3 三層串聯
R = [5/1e-2, 10/1e-1, 5/1e-3]; v = 60/sum(R); close(v*25*18000/1e6, 4.82e-3, 1e-5)
kv = 20/sum(R); kh = (5*1e-2 + 10*1e-1 + 5*1e-3)/20; N['22_3'] = dict(kv=kv, kh=kh)
# ---- SM-2018-3 流網
n = dict(a=4.5, b=5, c=6, d=7, e=8); dh = .63
N['18_3'] = dict(n=n, h={k: 6.3 - dh*x for k, x in n.items()}, u={k: (6.3 - dh*x + 1.6)*GW for k, x in n.items()})
for k, x in dict(a=49.7, b=46.6, c=40.4, d=34.2, e=28.1).items(): close(N['18_3']['u'][k], x, .06)
close(3.5e-6*6.3*.3, 6.615e-6, 1e-9)
# ---- 開挖繞流：外側水位、流徑起點、開挖面、壁底
def wall(w, s, e, t): Lp = (t - s) + (t - e); return dict(w=w, s=s, e=e, t=t, dh=e - w, L=Lp, i=(e - w)/Lp)
N['walls'] = [dict(id='SM-2020-2', icr=.998, **wall(.5, .5, 4, 10)), dict(id='SM-2010-3', icr=.835, **wall(1, 2, 4, 5)), dict(id='SM-2017-4', icr=.86, **wall(1, 1, 8, 14))]
for w, L_, ii, fs in zip(N['walls'], (15.5, 4, 19), (.2258, .75, .3684), (4.42, 1.11, 2.33)):
    close(w['L'], L_, 1e-9); close(w['i'], ii, 1e-3); close(w['icr']/w['i'], fs, .01)
if __name__ == '__main__': print('ok', kv, kh, N['18_3']['u'])
