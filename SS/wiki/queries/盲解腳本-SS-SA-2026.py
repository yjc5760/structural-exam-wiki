from math import *
import numpy as np
E=2040
print("== SS1")
for A,n in((91.43,'表值'),(89.98,'板件')):
    An=A-4*2.3*1.4;Ae=.9*An;Y=.9*3.3*A;R=.75*5*Ae
    Anv=2*(22-3.5*2.3)*1.4;Agv=2*22*1.4;Ant=2*(6-1.15)*1.4;Agt=2*6*1.4
    a,b=5*Ant,.6*5*Anv
    bs=.75*min((.6*3.3*Agv+a) if a>=b else (b+3.3*Agt), a+b)*2
    print(n,"An",An,"Ae",Ae,"Y",Y,"R",R,"BS",bs,"a,b",a,b)
print("comb",140,216,120+30+120,120+60+120,90-120)
def pn(A,Fy,s):
    l=s/pi*sqrt(Fy/E);F=(exp(-.419*l*l) if l<=1.5 else .877/l/l)*Fy
    return l,F,.85*A*F
print("== SS2",8.93,16/sqrt(3.3),25/sqrt(3.3),222/9,68/sqrt(3.3))
for kx,ky in((1.2,.65),(1.2,1),(1,.5),(1.2,.8)):
    sx,sy=kx*400/10.8,ky*400/6.32;print(kx,ky,sx,sy,pn(91.43,3.3,max(sx,sy)))
print("== SS3")
l,F,P=pn(159,3.3,600/7.14);Py=3.3*159
Lp=80*7.14/sqrt(3.3);FL=2.6;Lr=7.14*155/FL*sqrt(1+sqrt(1+1.3*FL**2))
Mp=3130*3.3;Mr=FL*2820
lx=600/20.8/pi*sqrt(3.3/E);Pe=Py/lx**2;B1=1/(1-120/Pe);Mu=45*B1
print("lc",l,"Fcr",F,"phiPn",P,120/P,"Lp,Lr",Lp,Lr,"Pe1",Pe,"B1",B1,Mu)
x=120/.9/Py;print("web lim",x,51/sqrt(3.3)*(2.33-x),452/11,"fl",150/18,17/sqrt(3.3))
for Cb in(1,12.5/(2.5+3*.75+4+3*.75)):
    Mn=min(Mp,Cb*(Mp-(Mp-Mr)*(600-Lp)/(Lr-Lp)));m=.9*Mn/100
    print("Cb",Cb,"phiMn",m,"IR",120/P+8/9*Mu/m)
print("phiVn",.9*.6*3.3*48.8*1.1)
print("== SS4")
s=sqrt(.5);T=[1.3*3.3*a for a in(42,28,14)];C=[1.15*t for t in T];u=[(c-t)*s/2 for c,t in zip(C,T)]
print("T",T,"C",C,"uplift/col",u)
for i in(2,1,0):
    print("story",i+1,"comp",sum(C[j]*s for j in range(i+1,3))-sum(u[i:]),"tens",sum(T[j]*s for j in range(i+1,3))+sum(u[i:]),"simple",sum(C[j]*s for j in range(i+1,3)))
print("cap",pn(159,2.5,400/7.14),.9*2.5*159, 68/sqrt(2.5),14/sqrt(2.5))
print("== SA1")
EI=240000.;F=(5*4**4/8/EI-5*12**4/8/EI)/(1/1e4+12**3/3/EI+4**3/3/EI);R=-F
print("F",F,"MA",R*12-360,"MD",-R*4-40,"x from B",R/5,"from A",12-R/5,"Mmax",R*R/10)
print("== SA2",[(L/sqrt(3)*(L*L-L*L/3)/L/56,L-L/sqrt(3)) for L in(12.,16.)])
print("== SA3");a,b=np.linalg.solve([[1.25,.5],[.5,4/3+.8]],[360,300]);print(a+.5*b,-360+.25*a,.5*a+b,-300+b/3,.8*b,.4*b,300+b/6)
print("== SA4")
# 獨立路徑：元素勁度組裝(u,v,theta CCW) 再換號
def el(EI,EA,p,q):
    L=hypot(q[0]-p[0],q[1]-p[1]);c,sn=(q[0]-p[0])/L,(q[1]-p[1])/L
    k=EI/L**3*np.array([[0,0,0,0,0,0],[0,12,6*L,0,-12,6*L],[0,6*L,4*L*L,0,-6*L,2*L*L],[0]*6,[0,-12,-6*L,0,12,-6*L],[0,6*L,2*L*L,0,-6*L,4*L*L]],float)
    T=np.zeros((6,6));t=np.array([[c,sn,0],[-sn,c,0],[0,0,1]]);T[:3,:3]=t;T[3:,3:]=t
    return T.T@k@T,T,L
def eq(w,L): return np.array([0,w*L/2,w*L*L/12,0,w*L/2,-w*L*L/12])
B=[[0,0,1],[0,0,0],[-1,0,0]];Cc=[[0,0,1],[0,0,0],[0,-1,0]];Z=np.zeros((3,3))
K=np.zeros((3,3));f=np.zeros(3)
for ei,p,q,Gp,Gq,w in((160000,(0,0),(0,6),Z,B,-10),(120000,(0,6),(12,6),B,Cc,-5),(100000,(12,2),(12,6),Z,Cc,0)):
    k,T,L=el(ei,0,p,q);G=np.vstack([Gp,Gq]);K+=G.T@k@G;f+=G.T@T.T@eq(w,L)
print(K,f)
