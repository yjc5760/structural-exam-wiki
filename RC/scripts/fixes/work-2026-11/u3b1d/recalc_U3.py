from math import sqrt,pi,ceil
r=lambda x,n=3: round(x,n)
def Ie(Icr,Ig,Mcr,Ma): 
    t=(2/3*Mcr/Ma); return Ig if t>=1 else min(Ig,Icr/(1-t*t*(1-Icr/Ig)))
fr=2*sqrt(280); out={}
# 2006-3
Ec=2.04e6/8; b=30;h=50;Ig=b*h**3/12;Mcr=fr*Ig/25
A1,d1,A2,d2=3*6.47,42,2*6.47,34;n=8
a,bq,c=b/2,n*(A1+A2),-n*(A1*d1+A2*d2);kd=(-bq+sqrt(bq*bq-4*a*c))/(2*a)
Icr=b*kd**3/3+n*A1*(d1-kd)**2+n*A2*(d2-kd)**2
MD,MDL=8*800**2/8,8*800**2/8+5000*800/4
D=5*8*800**4/384/(Ec*Ie(Icr,Ig,Mcr,MD)); DL=(5*8*800**4/384+5000*800**3/48)/(Ec*Ie(Icr,Ig,Mcr,MDL))
out['2006-3 kd,Icr,dP']=(r(kd,2),round(Icr),r(DL-D))
# 2008-1
Ec=255000;b=40;h=70;d=60;dp=10;As,Asp=50,20;Ig=b*h**3/12;Mcr=fr*Ig/35;w=6.72;L=500;P=2000
a,bq,c=b/2,7*Asp+8*As,-(7*Asp*dp+8*As*d);kd=(-bq+sqrt(bq*bq-4*a*c))/(2*a)
Icr=b*kd**3/3+7*Asp*(kd-dp)**2+8*As*(d-kd)**2;Ma=P*L+w*L*L/2;I=Ie(Icr,Ig,Mcr,Ma)
di=P*L**3/(3*Ec*I)+w*L**4/(8*Ec*I);lam=1.4/(1+50*Asp/(b*d))
out['2008-1 kd,Icr,Ie,total']=(r(kd,2),round(Icr),round(I),r(di*(1+lam)))
# 2007-2
Ec=15000*sqrt(280);n=2.04e6/Ec;b=30;h=60;Ig=b*h**3/12;Mcr=fr*Ig/30
d1=60-4-1.27-1.27;d2=d1-2.54-2.5;As=20.28;Asp=8.55;dp=6.5
a,bq,c=b/2,(n-1)*Asp+n*2*As,-((n-1)*Asp*dp+n*As*(d1+d2));kd=(-bq+sqrt(bq*bq-4*a*c))/(2*a)
Icr=b*kd**3/3+(n-1)*Asp*(kd-dp)**2+n*As*((d1-kd)**2+(d2-kd)**2)
wD=2.4*.3*.6*10+1;ws=wD+4;wt=wD+20
dfl=lambda w:5*w*800**4/384/(Ec*Ie(Icr,Ig,Mcr,w*800**2/8))
DD,DS,DT=dfl(wD),dfl(ws),dfl(wt);rho=Asp/(b*(d1+d2)/2)
out['2007-2 ㈠..㈤']=(r(DD),r(DS),r(DS-DD),r(DT-DD),r(DT+1.4/(1+50*rho)*DS,2),r(DT+2/(1+50*rho)*DS,2))
# 2018-3
cc=4+1.27;out['2018-3 smax,width']=(r(min(38-2.5*cc,30),2),min(40+2*min(120,130,150),120))
# footings λs=1
def oneway(qu,B,cant,d,As,fc,ls=1): 
    Vu=qu*B*(cant-d)/1e4*100 if False else qu*B/100*(cant-d)/100
    Vc=2.12*ls*(As/(B*d))**(1/3)*sqrt(fc)*B*d/1000*0.75; return r(Vu,2),r(Vc,2)
def punch(Pu,qu,B,c,d,fc,ls=1):
    bo=4*(c+d);Vu=qu*(B*B-(c+d)**2)/1e4;coef=min(1.06,1.59,0.265*(2+40*d/bo))
    return r(Vu,2),r(0.75*coef*ls*sqrt(fc)*bo*d/1000,2)
out['2007-3 one/punch']=(oneway(27.5556,300,127.5,50,50,280),punch(248,248/9,300,45,50,280))
out['2025-1 punch']=punch(216,24,300,40,50,280)
d=80-7.5-1.27-1.27;qu=25.5
k=0.9*4200**2/(1.7*210*400);Mu=qu/10*400*177.5**2/2
As=(0.9*4200*d-sqrt((0.9*4200*d)**2-4*k*Mu))/(2*k)
out['2017-3 d,As,one,punch']=(r(d,2),r(As,2),oneway(qu,400,177.5,d,13*5.067,210),punch(408,qu,400,45,d,210))
# 2017-3 thickening: find h for both checks with As=max(req,0.0018Ag) rounded to D25
for h in range(80,101):
    d=h-7.5-2.54;Mu=qu/10*400*177.5**2/2
    As=(0.9*4200*d-sqrt((0.9*4200*d)**2-4*k*Mu))/(2*k);As=max(As,0.0018*400*h);nb=ceil(As/5.067)
    o=oneway(qu,400,177.5,d,nb*5.067,210);p=punch(408,qu,400,45,d,210)
    if o[1]>=o[0] and p[1]>=p[0]: out['2017-3 min h (D25 rounded)']=(h,r(d,2),nb);break
# 2020-3
ls=sqrt(2/(1+0.04*35));bo=540;Vu=4.6*(72-1.35**2);Vcw=0.53*ls*sqrt(280)*bo*35/1000;Vs=Vu/0.75-Vcw
out['2020-3 Vu,phiVc,s,phiVnmax']=(r(Vu,2),r(0.75*1.06*ls*sqrt(280)*bo*35/1000,2),r(10.136*4200*35/(Vs*1000),2),r(0.75*1.59*sqrt(280)*bo*35/1000,1))
# 2021-3
ls=sqrt(2/(1+0.04*45));bo=380;d=45
Jc=d*95**3/6+95*d**3/6+d*95*95**2/2;phivc=0.75*1.06*ls*sqrt(280)
emax=(phivc-100000/(bo*d))/(0.4*100000*47.5/Jc)
out['2021-3 e,col,corner,e_mt']=(r(15*3.6,1),r(0.75*1.06*ls*sqrt(280)*bo*d/1000,1),r(0.75*1.06*ls*sqrt(280)*(80+pi*37.5/2)*d/1000,1),r(emax,1))
for k_,v in out.items(): print(k_,v)
