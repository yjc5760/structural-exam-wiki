# 獨立重算 RC-U4-2+U4-3+U4-4 批1 主線值（落實檢查 RECHECK-RC-U4-2-B1）
import math, numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[2]/'RC/raw/solutions'
txt=lambda q:(R/q/f'{q}.md').read_text(encoding='utf-8')
mism=[];miss=[];n=0
def chk(q,name,val,ref,tol=0.006,s=None):
    global n; n+=1
    ok=abs(val-ref)<=tol*max(1,abs(ref))
    if not ok: mism.append((q,name,val,ref))
    if s is not None and s not in txt(q): miss.append((q,name,s))
    print(f"{q:10s} {name:28s} calc={val:12.4f} pub={ref:10.4f} {'OK' if ok else 'MISMATCH'}" + ('' if s is None or s in txt(q) else '  [字串未見:'+s+']'))
sq=math.sqrt
# ---- RC-2024-4：剛度法有限元素（一致節點載重：均佈向上 w＋錨碇垂直力＋錨碇彎矩）
L=12.0;P=120.0
a,b,c=np.linalg.solve([[0,0,1],[36,6,1],[144,12,1]],[-25,15,0])  # cm
e=lambda x:(a*x*x+b*x+c)/100; de=lambda x:(2*a*x+b)/100
w=-P*2*a/100  # 向上 tf/m
NE=48; h=L/NE; EI=1.0
K=np.zeros((2*NE+2,)*2); F=np.zeros(2*NE+2)
for i in range(NE):
    k=EI/h**3*np.array([[12,6*h,-12,6*h],[6*h,4*h*h,-6*h,2*h*h],[-12,-6*h,12,-6*h],[6*h,2*h*h,-6*h,4*h*h]])
    d=[2*i,2*i+1,2*i+2,2*i+3]; K[np.ix_(d,d)]+=k
    F[d]+=w*np.array([h/2,h*h/12,h/2,-h*h/12])   # 上為正
# 錨碇：A 端向下 P e'(0)、B 端向下 P|e'(L)|；A 端錨碇彎矩：P 在形心上方 25 cm 向右 → 順時針 30 tf·m（逆時針為正 → −30）
F[0]+=-P*de(0); F[-2]+=-P*abs(de(L)); F[1]+=-P*abs(e(0))
free=[i for i in range(2*NE+2) if i not in (0,1,2*NE)]
u=np.zeros(2*NE+2); u[free]=np.linalg.solve(K[np.ix_(free,free)],F[free])
Rxn=K@u-F
RB=Rxn[2*NE]; VA=Rxn[0]; MA=Rxn[1]
chk('RC-2024-4','R_B (FE) tf',RB,0.25,s='0.25 tf（向上）')
chk('RC-2024-4','V_A tf (down=-)',-VA,0.25)
chk('RC-2024-4','|M_A| tf·m',abs(MA),3.0,s='3.0 tf·m')
chk('RC-2024-4','錨碇垂直力 A',P*de(0),13.5,s='13.5'); chk('RC-2024-4','錨碇垂直力 B',P*abs(de(L)),8.5,s='8.5')
chk('RC-2024-4','w tf/m',w,1.8333,s='1.8333')
M2=lambda x:RB*(L-x); eC=lambda x:e(x)*100-M2(x)/P*100
chk('RC-2024-4','e_C(0)',eC(0),-27.5,s='−27.5'); chk('RC-2024-4','e_C(6)',eC(6),13.75,s='+13.75'); chk('RC-2024-4','e_C(3)',eC(3),0.0,tol=0.01)
# 一致鋼腱：改中央偏心 em
from scipy.integrate import quad
def RBof(e0,em,eL):
    aa,bb,cc=np.linalg.solve([[0,0,1],[36,6,1],[144,12,1]],[e0,em,eL])
    return 3*P/L**3*quad(lambda x:(aa*x*x+bb*x+cc)/100*(L-x),0,L)[0]
from scipy.optimize import brentq
chk('RC-2024-4','一致：中央 e_m',brentq(lambda m:RBof(-25,m,0),0,20),12.5,s='+12.5 cm')
chk('RC-2024-4','一致：固定端 e_0',brentq(lambda z:RBof(z,15,0),-40,0),-30.0)
chk('RC-2024-4','C 線本身 R_B',RBof(-27.5,13.75,0),0.0,tol=1e-4)
# ---- RC-2019-4
A=40*180;I=40*180**3/12;n_=1970000/(15000*sq(350));Pj=12300*30/1000
for nm,f,ref in [('P2,Cen',1.05,328.1),('P1 friction',0.30,335.04)]:
    om=0.0049*18+0.25*4*f/36; chk('RC-2019-4',nm,Pj*math.exp(-om),ref)
P2c=Pj*math.exp(-(0.0049*18+0.25*4*1.05/36)); P1c=Pj*math.exp(-(0.0049*18+0.25*4*0.30/36))
dfc_c=P2c*1000/A+P2c*1000*60*75/I; dfc_e=Pj*1000/A+Pj*1000*(-45)*45/I
chk('RC-2019-4','Δfc 跨中',dfc_c,121.53,s='121.53'); chk('RC-2019-4','Δfc 端部',dfc_e,12.81,s='12.81')
chk('RC-2019-4','n',n_,7.020,s='7.020')
chk('RC-2019-4','P1,Cen',P1c-n_*dfc_c*30/1000,309.4,s='309.4')
chk('RC-2019-4','P1,End',Pj-n_*dfc_e*30/1000,366.3,s='366.3')
chk('RC-2019-4','P2,End',Pj,369.0,s='369.0')
# ---- RC-2022-3
A=45*20*2+17.5*50; fpc=200000/A; Vcw=(0.93*sq(420)+0.3*fpc)*17.5*78/1000
wD=A/1e4*2.4+1.1; Vu=1.2*wD*(10-0.45)+1.6*25; Vs=Vu/0.75-Vcw; s=1.4266*2800*78/(Vs*1000)
chk('RC-2022-3','A',A,2675,s='2675'); chk('RC-2022-3','fpc',fpc,74.77,s='74.77'); chk('RC-2022-3','Vcw',Vcw,56.63,s='56.63')
chk('RC-2022-3','Vu (h/2)',Vu,59.96,s='59.96'); chk('RC-2022-3','Vs',Vs,23.32,s='23.32'); chk('RC-2022-3','s',s,13.4,s='13.4')
chk('RC-2022-3','1.2D+E+L (h/2)',1.2*wD*9.55+0.25*wD*9.55+25,49.12,s='49.1')
chk('RC-2022-3','1.06√fc bw d',1.06*sq(420)*17.5*78/1000,29.65,s='29.65')
chk('RC-2022-3','@15 φVn',0.75*(Vcw+1.4266*2800*78/15/1000),58.05,s='58.05')
chk('RC-2022-3','s (x=dp)',1.4266*2800*78/((1.2*wD*9.22+40)/0.75-Vcw)/1000,13.9,s='13.9')
# ---- RC-2010-4
A=4500;Z=50*90**2/6;MG=0.45*2.4*15**2/8*1e5;ML=1.5*15**2/8*1e5;Pi=200000;Pe=170000
fti=0.8*sq(280);fte=1.6*sq(280);ft=2*sq(350)
eu=(Pi/A+MG/Z+fti)*Z/Pi; el=((MG+ML)/Z-Pe/A-ft)*Z/Pe
chk('RC-2010-4','e上限',eu,34.71,s='34.71'); chk('RC-2010-4','e下限',el,12.83,s='12.83')
es=(Pi/A+fte)*Z/Pi; Mst=Z*(Pe/A+Pe*es/Z+ft)-MG; Mcu=Z*(Pe/A+Pe*eu/Z+ft)-MG
chk('RC-2010-4','直線 e',es,24.04,s='24.04'); chk('RC-2010-4','直線 ML',Mst/1e5,61.24,s='61.24')
chk('RC-2010-4','曲線 ML',Mcu/1e5,79.38,s='79.38'); chk('RC-2010-4','ΔM',(Mcu-Mst)/1e5,18.1,s='18.1')
chk('RC-2010-4','ηMG',0.85*MG/1e5,25.8,s='25.8'); chk('RC-2010-4','fti',fti,13.39,s='13.39')
# ---- RC-2025-4
A=4800;Z=40*120**2/6;MG=0.48*2.4*144/8*1e5;ML=1.5*144/8*1e5;Pi=200000;Pe=170000
fti=0.8*sq(320);ft=2*sq(420)
chk('RC-2025-4','e上限',(Pi/A+MG/Z+fti)*Z/Pi,37.24,s='37.24')
chk('RC-2025-4','e下限',((MG+ML)/Z-Pe/A-ft)*Z/Pe,-15.07,s='15.07')
chk('RC-2025-4','fti',fti,14.31,s='14.31'); chk('RC-2025-4','ft U',ft,40.99,s='40.99')
chk('RC-2025-4','ft=0 下限對照',((MG+ML)/Z-Pe/A)*Z/Pe,8.08,s='8.08')
# ---- RC-2002-5
mu,k=0.4,0.0026
for nm,x,al,ref in [('F_B',5.35,0,0.986),('F_C',12.95,0.169,0.904),('F_D',18.30,0.169,0.891),('F_E',21.50,0.276,0.847)]:
    chk('RC-2002-5',nm,math.exp(-(mu*al+k*x)),ref,tol=0.0006,s=f'{ref:.3f}')
chk('RC-2002-5','損失%',100*(1-math.exp(-(mu*0.276+k*21.5))),15.3,s='15.3%')
# ---- RC-2016-4
A=1200;I=20*60**3/12;Pi=0.7*19000*3.95
fcgs=Pi/A+Pi*15**2/I;dfp=6*fcgs;P=(0.7*19000-dfp)*3.95
chk('RC-2016-4','Δf_pES',dfp,459.7,s='459.7')
chk('RC-2016-4','f_top',P/A-P*15*30/I,-21.13,s='21.13'); chk('RC-2016-4','f_bot',P/A+P*15*30/I,105.67,s='105.67')
chk('RC-2016-4','fr',2*sq(245),31.30,s='31.30'); chk('RC-2016-4','0.8√fci',0.8*sq(245),12.52,s='12.52'); chk('RC-2016-4','1.6√fci',1.6*sq(245),25.04,s='25.04')
# 精確解：Δf = n (P_after/A + P_after e²/I)
Pa=Pi/(1+6*3.95*(1/A+225/I)); chk('RC-2016-4','精確 Δf',(0.7*19000-Pa/3.95),444.3,s='444.3')
# ---- RC-2015-4
S=30*50**2/6;MD=0.15*0.30*2.4*1e3*0+360*144/8*100  # wD=360 kgf/m (2.4 tf/m3)
ML=140*S; F=70*30*50; ep=(ML/S*0+ (140-70)+MD/S)*S/F
chk('RC-2015-4','F tf',F/1000,105,s='105'); chk('RC-2015-4','e_p',ep,14.50,s='14.50'); chk('RC-2015-4','wL',8*ML/1200**2*100/1000,0.972,s='0.972')
# ---- RC-2020-4
w=1.6;L=15;MB=w*L*L/8;Pe=MB/0.35;eD=(w*L*L/8-MB/2)/Pe
chk('RC-2020-4','Pe',Pe,128.6,s='128.6'); chk('RC-2020-4','eD cm',eD*100,17.5,s='17.5')
Pi=Pe/0.8;A=4500;Z=50*90**2/6;Mres=(MB-Pi*0.35)*1e5  # 預力主彎矩只在 Pi；同位鋼腱
st=-Pi*1000/A-(-Mres)/Z; sb=-Pi*1000/A+(-Mres)/Z
chk('RC-2020-4','σtop',min(st,sb),-52.4,s='52.4'); chk('RC-2020-4','σbot',max(st,sb),-19.0,s='19.0')
print(f"\n重算 {n} 項；MISMATCHES: {len(mism)}；正本未見字串: {len(miss)}")
for m in mism+miss: print('  ',m)
