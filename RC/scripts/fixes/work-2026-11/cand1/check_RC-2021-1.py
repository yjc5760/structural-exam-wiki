import math,re
P='../../RC/raw/solutions/RC-2021-1/RC-2021-1.md'; s=open(P,encoding='utf-8').read()
fc,fy,fyt=240,4200,2800; bw,d,bf=40,60,100; sq=math.sqrt(fc)
wu=1.2*1.8+1.6*4.5; Mu=wu*8
# flexure
A=0.85*fc*bf; a=(d-math.sqrt(d*d-2*Mu*1e5/0.9/A)); As=A*a/fy; c=a/0.85; et=0.003*(d-c)/c
Asmin=max(14,0.8*sq)/fy*bw*d
Vu=wu*(4-0.6); Vc=0.53*sq*bw*d/1e3; Vs=Vu/0.75-Vc; Av=2*0.7133; sreq=Av*fyt*d/Vs/1e3
thr=1.06*sq*bw*d/1e3; thrSI=sq*bw*d/3/1e3; vsm=2.12*sq*bw*d/1e3; vsmSI=2/3*sq*bw*d/1e3
Vs10=Av*fyt*d/10/1e3; Vs15=Av*fyt*d/15/1e3; Vs30=Av*fyt*d/30/1e3
avmin=max(0.2*sq,3.5)*bw*10/fyt
C=[("wu","%.2f"%wu,"9.36"),("Mu","%.2f"%Mu,"74.88"),("a","%.2f"%a,"7.23"),("As","%.2f"%As,"35.13"),("et","%.5f"%et,"0.01815"),
("Asmin","%.2f"%Asmin,"8.00"),("Vu","%.2f"%Vu,"31.82"),("Vc","%.2f"%Vc,"19.71"),("phiVc","%.2f"%(0.75*Vc),"14.78"),("Vs","%.2f"%Vs,"22.73"),
("sreq","%.2f"%sreq,"10.55"),("thr","%.2f"%thr,"39.41"),("vsmax","%.2f"%vsm,"78.82"),("cap max","%.2f"%(0.75*(Vc+vsm)),"73.90"),
("smaxcode","%.0f"%min(d/2,60),"30"),("Vs10","%.2f"%Vs10,"23.97"),("cap10","%.2f"%(0.75*(Vc+Vs10)),"32.75"),
("Vs30","%.2f"%Vs30,"7.99"),("cap30","%.2f"%(0.75*(Vc+Vs30)),"20.77"),("Vs15","%.2f"%Vs15,"15.98"),("cap15","%.2f"%(0.75*(Vc+Vs15)),"26.76"),
("avmin","%.3f"%avmin,"0.500"),("0.2sq","%.2f"%(0.2*sq),"3.10"),("old thr","%.2f"%thrSI,"12.39"),("old vsmax","%.2f"%vsmSI,"24.79"),("old cap","%.2f"%(0.75*(Vc+vsmSI)),"33.37"),
("conv","%.2f"%(0.33*math.sqrt(10.197)),"1.05")]
mm=0
for k,c_,p in C:
    if c_!=p: print("DIFF",k,c_,p)
# tolerate known md roundings (Vs 22.72 from rounded 42.43-19.71; cap10 32.76 from rounded sums; old vsmax 24.78 md)
tol={"Vs":"22.72","cap10":"32.76","old vsmax":"24.78"}
for k,c_,p in C:
    if c_!=p and tol.get(k)!=p and not (k in tol and abs(float(c_)-float(tol[k]))<=0.011): mm+=1
for v in ["39.41","78.82","73.90","30 cm","0.500","20.77","26.76","10.55","s = 10"]:
    if v not in s: mm+=1; print("NOT IN MD",v)
i5=s.index("## 5."); main=s[s.index("## 2."):i5]
for v in ["7.24","35.17","12.39","24.78","33.37","frac{1}{3}","frac{2}{3}","= 15 \\text{ cm}","d/4 = 15"]:
    for m in re.finditer(re.escape(v),main): print("RESIDUE",v,"|",main[max(0,m.start()-50):m.end()+30].replace("\n"," "))
print("MISMATCHES:",mm)
