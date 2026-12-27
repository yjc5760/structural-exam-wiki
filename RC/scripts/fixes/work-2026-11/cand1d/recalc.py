import math,re,sys
R='../../RC/raw/solutions/'
out=[];mis=0
def chk(name,val,pub,tol):
    global mis
    ok=abs(val-pub)<=tol
    if not ok: mis+=1
    out.append(f"{'OK ' if ok else 'XX '}{name}: calc={val:.5g} pub={pub}")
# ---- RC-2004-2
b,h,d,fc,fy=40,70,60,280,4200
sw=0.4*0.7*2.4
D=5+sw; L=2
Wu=max(1.4*D,1.2*D+1.6*L)
RB=Wu*10*5/8; RA=Wu*10-RB
MD=RA*4-Wu*4**2/2
MB=-Wu*2**2/2
# shear integral cross-check
n=40000;dx=4/n;Mi=sum((RA-Wu*(i+0.5)*dx)*dx for i in range(n))
Mu=MD*1e5
Rn=Mu/(0.9*b*d*d); rho=0.85*fc/fy*(1-math.sqrt(1-2*Rn/(0.85*fc)))
As=rho*b*d
As5=5*8.19; a=As5*fy/(0.85*fc*b); c=a/0.85; et=0.003*(d-c)/c
phiMn=0.9*As5*fy*(d-a/2)/1e5
Asmin=max(0.8*math.sqrt(fc)/fy,14/fy)*b*d
# clear spacing: 40-2*4cover-2*1.27-5*3.23 /4
cov=4.0; sclr=(b-2*cov-2*1.27-5*3.23)/4
# phiMn,max at et=0.005
cmax=3/8*d; amax=0.85*cmax; Asmax=0.85*fc*b*amax/fy; phiMnmax=0.9*Asmax*fy*(d-amax/2)/1e5
for k,v,p,t in [("Wu",Wu,10.01,0.006),("RA",RA,37.52,0.01),("RB",RB,62.54,0.01),("MD",MD,70.0,0.06),("MD_int",Mi,70.0,0.06),("MB",MB,-20.0,0.03),("As_req",As,35.52,0.02),("a",a,None or a,1),("et",et,0.00547,0.000006),("phiMn",phiMn,78.9,0.06),("Asmin",Asmin,8.00,0.006),("s_clear",sclr,3.33,0.01),("phiMnmax",phiMnmax,82.6,0.06),("Asmax",Asmax,43.35,0.01)]:
    chk("2004-2 "+k,v,p,t)
# old combination
Wo=1.4*D+1.7*L; RBo=Wo*50/8; RAo=Wo*10-RBo; MDo=RAo*4-Wo*8
chk("2004-2 old Wu",Wo,11.34,0.01); chk("2004-2 old MD",MDo,79.4,0.06)
Rno=MDo*1e5/(0.9*b*d*d); Aso=0.85*fc/fy*(1-math.sqrt(1-2*Rno/(0.85*fc)))*b*d
chk("2004-2 old As",Aso,41.3,0.06)
# ---- RC-2021-1
fc,fy,fyt,bw,bf,hf,d=240,4200,2800,40,100,10,60
Wu=1.2*1.8+1.6*4.5; Mu=Wu*64/8
q=Mu/0.9*1e5/(0.85*fc*bf)  # a(d-a/2)=q
a=d-math.sqrt(d*d-2*q); As=0.85*fc*bf*a/fy; c=a/0.85; et=0.003*(d-c)/c
Vu=Wu*(4-d/100); Vc=0.53*math.sqrt(fc)*bw*d/1000; Vs=Vu/0.75-Vc
Av=2*0.7133; s=Av*fyt*d/(Vs*1000)
thr=1.06*math.sqrt(fc)*bw*d/1000; vsmax=2.12*math.sqrt(fc)*bw*d/1000
phimax=0.75*(Vc+vsmax)
avmin=max(0.2*math.sqrt(fc)*bw*10/fyt,3.5*bw*10/fyt)
for k,v,p,t in [("Wu",Wu,9.36,0.001),("Mu",Mu,74.88,0.001),("a",a,7.233,0.0006),("As_req",As,35.13,0.006),("c",c,8.51,0.006),("et",et,0.01815,0.00001),("Vu",Vu,31.82,0.01),("Vc",Vc,19.70,0.01),("Vs",Vs,22.72,0.01),("s_strength",s,10.55,0.01),("thr",thr,39.41,0.006),("Vsmax",vsmax,78.82,0.006),("phi(Vc+Vsmax)",phimax,73.90,0.01),("Avmin(s=10)",avmin,0.500,0.0006)]:
    chk("2021-1 "+k,v,p,t)
smax=min(s, min(d/2,60)) ; out.append(f"2021-1 s_final floor={math.floor(min(s,30)/1)} -> design 10 cm; d/2 limit={min(d/2,60)}")
print("\n".join(out)); print("MISMATCHES:",mis)
