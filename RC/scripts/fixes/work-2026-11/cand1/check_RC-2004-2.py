import math,re,sys
P='../../RC/raw/solutions/RC-2004-2/RC-2004-2.md'
s=open(P,encoding='utf-8').read()
b,h,d=40,70,60; fc,fy,Es=280,4200,2.04e6; ab=8.19; db=3.23; b1=0.85; ety=fy/Es
wsw=0.4*0.7*2.4
def phi(et): return 0.9 if et>=0.005 else 0.65+0.25*(et-ety)/(0.005-ety)
def sect(n):
    A=n*ab;a=A*fy/(0.85*fc*b);c=a/b1;et=0.003*(d-c)/c;Mn=A*fy*(d-a/2)/1e5;return A,a,c,et,phi(et),Mn
wu=max(1.4*(5+wsw),1.2*(5+wsw)+1.6*2); RB=wu*50/8; RA=10*wu-RB; MD=RA*4-wu*8; MB=-2*wu
Rn=MD*1e5/(0.9*b*d*d); rho=0.85*fc/fy*(1-math.sqrt(1-2*Rn/(0.85*fc))); As=rho*b*d
c5=22.5;a5=b1*c5;As5=0.85*fc*b*a5/fy;pM=0.9*As5*fy*(d-a5/2)/1e5
A4=sect(4);A5=sect(5);A6=sect(6)
wo=1.4*(5+wsw)+1.7*2; RBo=wo*50/8; RAo=10*wo-RBo; MDo=RAo*4-wo*8
Rno=MDo*1e5/(0.9*b*d*d); Aso=0.85*fc/fy*(1-math.sqrt(1-2*Rno/(0.85*fc)))*b*d
phiold=0.65+(A6[3]-0.002)*0.25/0.003
avail=b-2*(4+1.27); clr=(avail-5*db)/4
checks=[("1.4D","%.2f"%(1.4*(5+wsw)),"7.94"),("wu","%.2f"%wu,"10.01"),("RB","%.2f"%RB,"62.54"),("RA","%.2f"%RA,"37.52"),
 ("MD","%.1f"%MD,"70.0"),("MB","%.1f"%MB,"-20.0"),("Rn","%.2f"%Rn,"54.05"),("rho","%.5f"%rho,"0.01480"),("As","%.2f"%As,"35.52"),
 ("n","%.2f"%(As/ab),"4.34"),("phiMmax","%.1f"%pM,"82.6"),("As5max","%.2f"%As5,"43.35"),
 ("a4","%.2f"%A4[1],"14.45"),("phiMn4","%.1f"%(0.9*A4[5]),"65.4"),("Mn4","%.2f"%A4[5],"72.61"),
 ("a5","%.2f"%A5[1],"18.07"),("c5","%.2f"%A5[2],"21.25"),("et5","%.5f"%A5[3],"0.00547"),("phiMn5","%.1f"%(A5[4]*A5[5]),"78.9"),
 ("Asmin","%.2f"%(max(0.8*math.sqrt(fc),14)/fy*b*d),"8.00"),("Asmin08","%.2f"%(0.8*math.sqrt(fc)/fy*b*d),"7.65"),
 ("clear","%.2f"%clr,"3.33"),("avail","%.2f"%avail,"29.46"),("dact","%.1f"%(h-(4+1.27+db/2)),"63.1"),
 ("old wu","%.2f"%wo,"11.34"),("old RA","%.2f"%RAo,"42.53"),("old RB","%.2f"%RBo,"70.88"),("old MD","%.1f"%MDo,"79.4"),("old MB","%.1f"%(-2*wo),"-22.7"),
 ("old As","%.2f"%Aso,"41.26"),("old et6","%.5f"%A6[3],"0.00406"),("old phi6 new","%.3f"%A6[4],"0.820"),("old phiMn6","%.1f"%(A6[4]*A6[5]),"83.2"),
 ("old phi 0.002","%.3f"%phiold,"0.821"),("old phiMn 0.002","%.1f"%(phiold*A6[5]),"83.3"),
 ("ratio wu","%.0f"%((wo/wu-1)*100),"13"),("8wu over","%.0f"%((8/7-1)*100),"14")]
mm=0
for k,calc,pub in checks:
    ok = calc==pub
    # published-value presence in md (skip internal-only)
    if not ok: mm+=1; print("MISMATCH",k,calc,"vs",pub)
print("note: old φ with 0.002 start =",round(phiold,4),"(md cites 0.822/83.4 as old solution's rounding of c=25.49)")
# presence of key new values in md
for v in ["10.01","62.54","37.52","70.0","35.52","4.34","5-D32","40.95","18.07","21.25","0.00547","78.9","8.00","7.65","3.33","63.1","−20.0"]:
    if v not in s: mm+=1; print("NOT IN MD",v)
# residue scan: old values outside §1 誤讀 / §5 / footer
i5=s.index("## 5."); main=s[s.index("## 2."):i5]
for v in ["11.34","79.4","70.9","42.5","41.3","6-D32","6 根","49.14","0.00406","0.822","83.4","1.4(","1.7","兩排","過渡區","21.67","25.49","−22.7","-22.7"]:
    for m in re.finditer(re.escape(v),main):
        line=main[max(0,m.start()-60):m.end()+40].replace("\n"," ")
        print("RESIDUE?",v,"|",line)
print("MISMATCHES:",mm)
