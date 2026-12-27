# methods/moment-magnifier-method 修正前驗算（規則 1 條件 ①）：現行式 vs 正本、舊慣例等價、混搭誤差、0.4 下限影響
import math; pi=math.pi; Ec=15000*math.sqrt(280)
def cur(M1abs,M2,single,klu,r,EI,Pu):
    rat=-(M1abs/M2) if single else M1abs/M2             # 現行：單曲率負
    lim=min(40,34+12*rat); Cm=0.6-0.4*rat; Pc=pi**2*EI/klu**2/1e3
    d=max(1,Cm/(1-Pu/(0.75*Pc))); return dict(rat=rat,lim=lim,Cm=Cm,Pc=Pc,d=d,Mc=d*M2,slender=klu/r>lim)
def old(M1abs,M2,single,klu,r,EI,Pu,floor=True):
    rat=(M1abs/M2) if single else -(M1abs/M2)            # 318-02：單曲率正
    lim=min(40,34-12*rat); Cm=0.6+0.4*rat; Cm=max(0.4,Cm) if floor else Cm; Pc=pi**2*EI/klu**2/1e3
    d=max(1,Cm/(1-Pu/(0.75*Pc))); return dict(lim=lim,Cm=Cm,d=d,Mc=d*M2,slender=klu/r>lim)
# RC-2016-3：雙曲率 35/40、kℓu=720、r=12、EI=0.25EcIg、Pu=130 → 正本 Cm 0.25、Pc 254.9、δ 1.0、Mc 40.0；舊 50.0
EI=0.25*Ec*40**4/12; a=cur(35,40,False,720,12,EI,130); b=old(35,40,False,720,12,EI,130)
print("2016-3 cur",{k:round(v,3) if isinstance(v,float) else v for k,v in a.items()}); print("2016-3 old(0.4)",round(b["Mc"],2))
assert abs(a["Cm"]-0.25)<1e-9 and abs(a["Pc"]-254.9)<0.1 and a["d"]==1 and abs(a["Mc"]-40)<1e-9 and abs(b["Mc"]-50.0)<0.05 and a["lim"]==40
# 無 0.4 下限時兩慣例等價
c=old(35,40,False,720,12,EI,130,floor=False); assert abs(c["Mc"]-a["Mc"])<1e-9 and abs(c["Cm"]-a["Cm"])<1e-9
# RC-2004-4 X：單曲率 M1=24.0、M2=27.2，kℓu=530、r=15、EI=0.4EcIg/(1+βdns)，βdns=240/400 → 正本 Cm .953、Pc 1607.6、δ 1.426、Mc 38.8
Pu=400; bd=240/400; EIx=0.4*Ec*(70*50**3/12)/(1+bd); x=cur(24.0,27.2,True,530,15,EIx,Pu); xo=old(24.0,27.2,True,530,15,EIx,Pu)
print("2004-4 X cur",{k:round(v,3) if isinstance(v,float) else v for k,v in x.items()})
assert abs(x["Cm"]-0.953)<5e-4 and abs(x["Pc"]-1607.6)<0.1 and abs(x["d"]-1.426)<5e-4 and abs(x["Mc"]-38.8)<0.05 and abs(x["lim"]-23.41)<0.005
assert abs(xo["Mc"]-x["Mc"])<1e-9   # 單曲率兩慣例相同
# RC-2004-4 Y：M1=21.6、M2=31.2，r=21 → 25.24 ≤ 25.69 不細長
y=cur(21.6,31.2,True,530,21,1,Pu); assert not y["slender"] and abs(y["lim"]-25.69)<0.005
# RC-2006-2：單曲率 15/27、ℓu=540、r=15、EI=0.4EcIg/1.3、Pu=400 → Cm .822、Mc 36.5；混搭（新符號配舊式）→ 限值 40 不放大 Mc=27
EI6=0.4*Ec*50**4/12/1.3; s=cur(15,27,True,540,15,EI6,400); print("2006-2 cur",round(s["Cm"],3),round(s["Mc"],2),s["slender"])
assert abs(s["Cm"]-0.8222)<1e-3 and abs(s["Mc"]-36.5)<0.05 and s["slender"]
mix_lim=min(40,34-12*(-15/27)); assert mix_lim==40 and 540/15<=mix_lim
# 0.4 下限何時有影響：0.6-0.4·rat<0.4 ⇔ 雙曲率 M1/M2>0.5；且只有當 δ 被 ≥1.0 截掉前 Cm/(1-…)… 在 2016-3 舊式 δ=1.25>1 才使結果不同
print("Cm 下限起作用：雙曲率且 M1/M2 > 0.5；RC-2016-3 為 0.875")
# M2,min = Pu(1.5+0.03h) cm
assert abs(400*(1.5+0.03*50)/100-12.0)<1e-9 and abs(130*(1.5+0.03*40)/100-3.51)<1e-9
print("ALL OK")
