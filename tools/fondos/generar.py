"""Dibuja los fondos f13 a f24 (c17/fondos). Uso, desde la raíz: python3 tools/fondos/generar.py"""
import numpy as np
from PIL import Image, ImageFilter
N=1200;y,x=np.mgrid[0:N,0:N]/N
H=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)/255
rng=np.random.default_rng(7)
def gauss(a,s):
    f=np.fft.rfft2(a);ky=np.fft.fftfreq(N)[:,None];kx=np.fft.rfftfreq(N)[None]
    return np.fft.irfft2(f*np.exp(-2*(np.pi*s)**2*(kx**2+ky**2)),s=a.shape)
def ruido(s,seed):
    a=gauss(np.random.default_rng(seed).normal(size=(N,N)),s);return a/a.std()
def malla(base,puntos,seed,dob=.10):
    """manchas de color que se funden, con el espacio algo doblado"""
    dx,dy=ruido(150,seed)*dob,ruido(150,seed+1)*dob;X,Y=x+dx,y+dy
    c=np.ones((N,N,3))*H(base)
    for px,py,r,h,f in puntos:
        w=np.exp(-(((X-px)**2+(Y-py)**2)/(2*r*r)))*f;c=c*(1-w[...,None])+H(h)*w[...,None]
    return c
def degr(cols,t):
    t=np.clip(t,0,1)*(len(cols)-1);i=np.minimum(t.astype(int),len(cols)-2);f=(t-i)[...,None];f=f*f*(3-2*f);C=np.array([H(h) for h in cols]);return C[i]*(1-f)+C[i+1]*f
def capas(cielo,lomas,luz=.10,suave=1.2):
    """lomas una delante de otra: cada una con su filo de luz y su sombra"""
    c=cielo
    for alto,amp,fr,fase,ha,hb,pend in lomas:
        L=alto+amp*np.sin(x*fr+fase)+amp*.45*np.sin(x*fr*2.3+fase*1.7)+pend*(x-.5)
        d=y-L;m=np.clip(d*N/suave+.5,0,1)[...,None]
        col=degr([ha,hb],np.clip(d/.42,0,1));col=col+luz*np.exp(-np.clip(d,0,1)/.018)[...,None]
        sombra=1-.16*np.exp(-np.clip(-d,0,1)/.05)[...,None]*(d<0)[...,None]
        c=c*sombra*(1-m)+col*m
    return c
F={}
F['f13']=malla('#CFF3E4',[(.1,.15,.32,'#8FE3CF',.9),(.85,.2,.3,'#F2FBD9',.95),(.75,.85,.34,'#7FD8E0',.85),(.2,.85,.28,'#E3FFF1',.9)],1)
F['f14']=malla('#FFD978',[(.15,.1,.35,'#FFF1C2',.95),(.9,.25,.3,'#FFB65C',.9),(.25,.9,.32,'#FFC24A',.8),(.85,.9,.3,'#FF9A6B',.85)],5)
F['f15']=malla('#C9BDF6',[(.12,.2,.3,'#EDE7FF',.95),(.85,.12,.32,'#A9B7FF',.9),(.8,.8,.34,'#B79CF0',.85),(.2,.9,.3,'#F3D4F7',.9)],9)
F['f16']=malla('#F7A8C0',[(.12,.12,.34,'#FFE1DC',.95),(.88,.3,.3,'#F2789F',.85),(.3,.9,.32,'#FFC9B8',.9),(.9,.92,.28,'#D9689E',.8)],13)
F['f17']=malla('#3A3F47',[(.15,.1,.34,'#6B7480',.85),(.9,.2,.3,'#23272E',.9),(.3,.85,.32,'#1B1E24',.9),(.85,.85,.28,'#59626E',.8)],17)
F['f18']=malla('#0E5B4A',[(.12,.12,.32,'#1F9E78',.85),(.9,.15,.3,'#063B3A',.9),(.25,.92,.34,'#042A2C',.9),(.85,.8,.28,'#35B58A',.75)],21)
# seda: pliegues de luz
def seda(a,b,c0,seed):
    q=ruido(170,seed)*.16;t=(x*.75+y*1.05+q)*3.1;p=.5+.5*np.sin(t*2*np.pi*.5+1.3*np.sin(t*1.7+ruido(220,seed+3)*.6))
    c=degr([a,b,c0],p**1.25*.92+.08*y);return c+.10*(p**9)[...,None]
F['f19']=seda('#0B1E5B','#3B6FE0','#BFE1FF',31)
F['f20']=seda('#6B1430','#E0496B','#FFD0B8',41)
F['f21']=capas(degr(['#F9D9B0','#FBE9CF'],y/.45),[(.36,.035,5.2,.4,'#F2BE86','#EBA565',.06),(.50,.045,4.3,2.1,'#E9A266','#D98549',-.10),(.64,.05,3.6,4.0,'#DB8A50','#BE6535',.12),(.80,.05,4.1,5.5,'#C06C3C','#8F4526',-.08)])
F['f22']=capas(degr(['#BFE8F5','#EAF8FA'],y/.4),[(.34,.022,7.5,.2,'#8FD3EA','#5DB7DC',.02),(.47,.028,6.4,1.9,'#57B0DA','#3390C8',-.04),(.60,.032,5.6,3.5,'#2F88C2','#1F6AAE',.05),(.74,.034,5.0,5.2,'#1E66A8','#124A86',-.05),(.88,.03,5.8,.9,'#124881','#0B2F5C',.03)])
# bosque en niebla: filas de pinos cada vez más oscuras
def pinos(c,alto,h1,h2,paso,seed,niebla):
    r=np.random.default_rng(seed);perfil=np.full(N,alto)+.025*np.sin(np.arange(N)/N*5+seed)
    X=np.arange(N)/N;top=perfil.copy();p=-.03
    while p<1.05:
        h=paso*r.uniform(2.0,3.8);w=h*.21;u=np.abs(X-p)/w;base=np.interp(p,X,perfil)
        dientes=.10*np.abs(((1-u)*6)%1-.5)
        top=np.minimum(top,np.where(u<1,base-h*(1-u)-0*u+h*dientes*(u>.06),9));p+=paso*r.uniform(.45,.95)
    d=y-top[None];m=np.clip(d*N/1.6+.5,0,1)[...,None]
    col=degr([h1,h2],np.clip(d/.34,0,1));return c*(1-m)+col*m
c=degr(['#DCE8E6','#F4EFE2','#E4EAE2'],y/.6)
for a,h1,h2,p,s in ((.40,'#B4CBC6','#D5E1DC',.035,1),(.53,'#84A8A0','#B3CAC2',.047,2),(.67,'#4E7C74','#85A89E',.062,3),(.84,'#1F4A45','#3E6B62',.082,4)):c=pinos(c,a,h1,h2,p,s,0)
F['f23']=c
# noche con luna
c=degr(['#070B24','#15204F','#3A3F85','#7A5C9E'],y/.72);r=np.random.default_rng(3)
im=np.zeros((N,N))
for _ in range(230):
    a,b=r.integers(0,N,1)[0],r.integers(0,int(N*.6),1)[0];im[b:b+2,a:a+2]=r.uniform(.25,1)
c=c+gauss(im,.8)[...,None]*1.5
d=np.hypot(x-.72,y-.22);c=c+np.exp(-(d/.19)**2)[...,None]*H('#8FA0E8')*.45;m=np.clip((.062-d)*N/1.5+.5,0,1)[...,None];c=c*(1-m)+H('#FFF6DF')*m
F['f24']=capas(c,[(.62,.03,6,1.0,'#3A3270','#2A2558',.05),(.74,.035,5,3.0,'#231F4E','#171536',-.07),(.87,.03,4.4,5.1,'#121030','#090818',.05)],luz=.05)
L={}
for k,a in F.items():
    a=np.clip(a+rng.normal(0,.004,a.shape),0,1);l=(a@np.array([.2126,.7152,.0722])).mean();L[k]=round(float(l),2)
    im=Image.fromarray((a*255).astype('uint8'));im.save('c17/fondos/'+k+'.webp',quality=82,method=6);im.resize((160,160),Image.LANCZOS).save('c17/fondos/'+k+'-m.webp',quality=70,method=6)
print(L)
