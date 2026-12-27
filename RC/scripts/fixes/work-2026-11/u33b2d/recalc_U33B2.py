# 落實檢查 RC-U3-3批2+U1-3+U2-3：主線值獨立重算（kgf-cm；現行 2023 年版／ACI 318-19 世代）
# 每筆：(題號, 名稱, 計算值, 正本公佈值字串, 容許相對誤差)；同時確認公佈字串出現在正本 .md
import sys, math
from pathlib import Path
R=Path(sys.argv[1])/"RC/raw/solutions"; S=math.sqrt; pi=math.pi
fc=280.; rf=S(fc); Ec=15000*rf
rows=[]
def c(q,k,v,pub,tol=0.003): rows.append((q,k,v,pub,tol))
# --- RC-2004-4（X70/Y50、單曲率、lu=530、k=1、1.2D+1.6L）
Pu=1.2*200+1.6*100; bd=1.2*200/Pu
Mxt,Mxb=1.2*8+1.6*9,1.2*12+1.6*8; Myt,Myb=1.2*10+1.6*12,1.2*10+1.6*6
rx=-min(Mxt,Mxb)/max(Mxt,Mxb); ry=-min(Myt,Myb)/max(Myt,Myb)
klx,limx=530/(0.3*50),34+12*rx; kly,limy=530/(0.3*70),34+12*ry
Ig=70*50**3/12; EIx=0.4*Ec*Ig/(1+bd); Pcx=pi**2*EIx/530**2/1e3
Cmx=0.6-0.4*rx; dx=max(1,Cmx/(1-Pu/(0.75*Pcx))); Mux=dx*max(Mxb,Pu*(1.5+0.03*50)/100)
for k,v,p in [("Pu",Pu,"400"),("klx",klx,"35.33"),("limx",limx,"23.41"),("kly",kly,"25.24"),("limy",limy,"25.69"),
 ("Pcx",Pcx,"1607.6"),("Cmx",Cmx,"0.953"),("dx",dx,"1.426"),("Mux",Mux,"38.8"),("Muy",max(Myt,Myb),"31.2")]: c("RC-2004-4",k,v,p)
assert klx>limx and kly<=limy
# lu=600 對照
Pc6=pi**2*EIx/600**2/1e3; c("RC-2004-4","X600 Mc",max(1,Cmx/(1-Pu/(0.75*Pc6)))*27.2,"45.1",0.005)
EIy=0.4*Ec*(50*70**3/12)/(1+bd); Pcy6=pi**2*EIy/600**2/1e3; c("RC-2004-4","Y600 Mc",max(1,(0.6-0.4*ry)/(1-Pu/(0.75*Pcy6)))*31.2,"34.9",0.005)
# --- RC-2016-3（Cm 無下限、δ≥1）
EI=0.25*Ec*40**4/12; Pc=pi**2*EI/720**2/1e3; Cm=0.6-0.4*35/40; dr=Cm/(1-130/(0.75*Pc))
c("RC-2016-3","Pc",Pc,"254.9"); c("RC-2016-3","Cm",Cm,"0.25"); c("RC-2016-3","d_raw",dr,"0.78",0.01)
c("RC-2016-3","Mc",max(1,dr)*40,"40.0"); c("RC-2016-3","M2min",130*(1.5+1.2)/100,"3.51")
c("RC-2016-3","old Mc",max(1,0.4/(1-130/(0.75*Pc)))*40,"50.0",0.005)
# --- RC-2006-2（一致題）
EI=0.4*Ec*50**4/12/1.3; Pc=pi**2*EI/540**2/1e3; Cm=0.6+0.4*15/27; d=Cm/(1-400/(0.75*Pc))
c("RC-2006-2","Pc",Pc,"1{,}362"); c("RC-2006-2","Mc",d*27,"36.5"); 
Ise=6*8.14*18**2; EIb=(0.2*Ec*50**4/12+2.04e6*Ise)/1.3; Pcb=pi**2*EIb/540**2/1e3
c("RC-2006-2","Mc better",Cm/(1-400/(0.75*Pcb))*27,"34.2",0.005)
# --- RC-2018-2（1.25fy、Mpr/H）
As=8*6.47; T=1.25*4200*As; a=T/(0.85*fc*50); Mpr=T*(43-a/2); Vc=Mpr/380; Vj=T-Vc; phVn=0.85*3.2*rf*2500
for k,v,p in [("T",T/1e3,"271.74"),("Mpr",Mpr/1e5,"85.82"),("Vcol",Vc/1e3,"22.58"),("Vj",Vj/1e3,"249.2"),("phVn",phVn/1e3,"113.8"),
 ("ratio",Vj/phVn,"2.19"),("bc",S(Vj/(0.85*3.2*rf)),"74.0"),("Vj330",(T-Mpr/330)/1e3,"245.7")]: c("RC-2018-2",k,v,p)
# --- RC-2022-4（需求狀態）
py,My,pu,Mu=0.005,220,0.020,245; pd=py+(232.5-My)/(Mu-My)*(pu-py); L=3.2
Lp=max(0.08*L+0.0022*0.0322*4200,0.0044*0.0322*4200); dy=py*L**2/3
dd=232.5/My*dy+(pd-py)*Lp*(L-0.5*Lp); du=Mu/My*dy+(pu-py)*Lp*(L-0.5*Lp)
for k,v,p in [("phid",pd,"0.0125"),("Lp",Lp,"0.595"),("dy cm",dy*100,"1.707"),("dd cm",dd*100,"3.099"),("mu_phi",pd/py,"2.50"),
 ("mu",dd/dy,"1.82"),("cap mu",du/dy,"2.63"),("cap du",du*100,"4.491")]: c("RC-2022-4",k,v,p)
# --- RC-2019-3（撓曲＋抗剪相加）
rho=(1e5/(0.6*9000)-0.53*rf)/2800; sh=rho*9000/500; fl=2*1.27/25; s=2*1.27/(fl+sh)
c("RC-2019-3","rho",rho,"0.003446"); c("RC-2019-3","shear",sh,"0.0620"); c("RC-2019-3","s",s,"15.5"); assert math.floor(s)==15
c("RC-2019-3","phVn@15",0.6*(0.53*rf+(2.54/15-fl)/18*2800)*9000/1e3,"104.8")
rho75=(1e5/(0.75*9000)-0.53*rf)/2800; c("RC-2019-3","s phi.75",2.54/(fl+rho75*18),"18.2",0.005)
# --- RC-2025-2（d=76、h=85）
d=76; At,Ab=8*8.14,6*8.14; fs=1.25*4200
Mm=At*fs*(d-At*fs/(0.85*fc*60)/2)/1e5; Mp=Ab*fs*(d-Ab*fs/(0.85*fc*60)/2)/1e5; Ve=(Mm+Mp)/9+9
sreq=5.08*2800*d/(Ve/0.75*1e3); Vcc=0.53*rf*60*d/1e3; Vx=Ve-2*1.70
for k,v,p in [("Mpr-",Mm,"218.90"),("Mpr+",Mp,"171.85"),("Ve",Ve,"52.42"),("sreq",sreq,"15.47"),("2h",170,"170"),
 ("Ve(1.7)",Vx,"49.02"),("Vc",Vcc,"40.44"),("phi(Vc+Vs)",0.75*(Vcc+2.54*2800*d/20/1e3),"50.60"),("phVs15",0.75*5.08*2800*d/15/1e3,"54.05")]: c("RC-2025-2",k,v,p)
# --- RC-2016-2（6db 控制）
d=63; fs=5250; Mn=19.41*fs*(d-19.41*fs/(0.85*fc*35)/2)/1e5; Mp=11.61*fs*(d-11.61*fs/(0.85*fc*35)/2)/1e5
Ve=(Mn+Mp)/7.5+3.4*7.5/2; Vcc=0.53*rf*35*d/1e3; smax=min(d/4,6*2.22,15); Vs13=2.13*4200*d/13/1e3
for k,v,p in [("Mpr-",Mn,"57.97"),("Mpr+",Mp,"36.17"),("Ve",Ve,"25.30"),("ratio",(Mn+Mp)/7.5/Ve,"0.496"),("Vc",Vcc,"19.56"),
 ("smax",smax,"13.32"),("Vsmax",2.12*rf*35*d/1e3,"78.2"),("phVn",0.75*(Vcc+Vs13),"47.18"),("Avmin",3.5*35*13/4200,"0.379")]: c("RC-2016-2",k,v,p)
assert math.floor(smax)==13
# --- RC-2003-2（25.4.2.4）
cov=4+1.27+2.87/2; scc=(60-2*cov)/4; cb=min(cov,scc/2); Ktr=40*3*1.27/(10*5); kk=min(2.5,(cb+Ktr)/2.87)
ld=4200/(3.5*rf)*2.87/kk
for k,v,p in [("cb",cb,"5.824"),("Ktr",Ktr,"3.05"),("ld",ld,"82.3"),("lst",1.3*ld,"107.0"),("lsc",0.0071*4200*2.87,"85.6"),
 ("ldc",max(0.075*4200/rf,0.0044*4200)*2.87,"54"),("old ld",0.28*4200/rf*2.87/2.5*2.87/2.87,"80.7")]: c("RC-2003-2",k,v,p,0.006)
assert math.ceil(1.3*ld/10)*10==110 and 150-55==95
# --- RC-2013-2（一致題）
hc=42; r1=0.3*hc*(2500/1764-1)*0.1; r2=0.09*hc*0.1; hx=(42-2*1.27-3.22)/4; so=min(15,max(10,10+(35-hx)/3))
for k,v,p in [("Ash/s",r1,"0.526"),("Ash2/s",r2,"0.378"),("hx",hx,"9.06"),("so raw",10+(35-hx)/3,"18.65"),("Ash req",r1*12,"6.31"),("Pu3 Ash/s",0.2*1.0*16/14*250000/(2800*1764)*hc,"0.486")]: c("RC-2013-2",k,v,p,0.004)
assert min(12.5,6*3.22,so)==12.5 and math.ceil(r1*12/1.27)==5
# ---- 比對
bad=0; miss=0
for q,k,v,pub,tol in rows:
    t=(R/q/f"{q}.md").read_text(encoding="utf-8")
    pv=float(pub.replace("{,}","")); ok=abs(v-pv)<=tol*max(1,abs(pv)) or abs(v-pv)<=0.5*10**(-len(pub.split('.')[-1])) if '.' in pub else abs(v-pv)<=tol*abs(pv)+0.5
    found=pub in t
    if not ok: bad+=1
    if not found: miss+=1
    if not ok or not found: print(f"{'MISMATCH' if not ok else ''}{' NOTFOUND' if not found else ''} {q} {k}: calc {v:.5g} pub {pub}")
print(f"共 {len(rows)} 值；MISMATCHES: {bad}；正本未見: {miss}")
