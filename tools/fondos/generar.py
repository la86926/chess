"""Dibuja los 24 fondos en SVG (c17/fondos/fNN.svg): se ven nítidos en cualquier pantalla.
Los degradados son manchas ovaladas que se funden (datos.json, ajustadas a las imágenes originales); las lomas, el bosque y la luna son trazos.
Uso, desde la raíz: python3 tools/fondos/generar.py · Las miniaturas fNN-m.webp salen de los SVG, a 176 px."""
import json,pathlib,numpy as np
AQUI=pathlib.Path(__file__).parent;DATOS=json.loads((AQUI/'datos.json').read_text())
def bez(p,cerrada=False):
    """trazo suave que pasa por los puntos"""
    d=[];n=len(p)
    for i in range(n-1):
        a=p[max(i-1,0)];b=p[i];c=p[i+1];e=p[min(i+2,n-1)]
        d.append(((b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6),(c[0]-(e[0]-b[0])/6,c[1]-(e[1]-b[1])/6),c))
    return d
def ruta(p):
    f=lambda q:' '.join(('%.1f'%v).rstrip('0').rstrip('.') for v in q)
    return 'M'+f(p[0])+''.join('C'+f(a)+' '+f(b)+' '+f(c) for a,b,c in bez(p))
R=[[(50,-5),(75,25),(100,70),(122,118),(150,178),(195,203),(250,262),(300,286),(332,312),(365,362),(400,430),(430,470),(500,595),(560,720),(602,797),(650,863),(700,918),(745,970),(800,1045),(880,1150),(920,1205)],
[(-5,58),(50,108),(100,150),(150,178),(195,205),(250,264),(300,288),(332,315),(365,366),(400,434),(430,474),(500,599),(560,724),(602,801),(650,867),(700,922),(745,974),(800,1049),(880,1154),(920,1209)],
[(-5,313),(60,338),(100,374),(135,428),(185,452),(250,447),(300,460),(350,481),(400,516),(440,566),(500,672),(560,785),(620,885),(700,985),(800,1085),(900,1205)],
[(-5,634),(100,650),(200,671),(300,716),(350,756),(400,816),(450,876),(500,931),(600,1001),(700,1071),(800,1141),(890,1205)],
[(-5,853),(100,912),(200,990),(300,1052),(400,1120),(525,1205)],
[(-5,1118),(100,1170),(170,1205)]]
H=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)/255
hx=lambda c:'#'+''.join('%02x'%int(round(min(1,max(0,v))*255)) for v in c)
n=lambda v:('%.1f'%v).rstrip('0').rstrip('.') if '.' in '%.1f'%v else '%.1f'%v
o3=lambda v:('%.3f'%v).rstrip('0').rstrip('.').replace('0.','.') or '0'
def hoja(defs,cuerpo):return '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1600" viewBox="0 0 1200 1200"><defs>'+defs+'</defs>'+cuerpo+'</svg>'
Q=np.array([0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1]);PERF=np.exp(-4.5*Q**2)*np.clip(1-Q**2,0,1)
def manchas(P,pre):
    """degradados ovalados que se funden unos sobre otros"""
    df='';cu='<path fill="%s" d="M-9-9h1218v1218H-9z"/>'%hx(P['b'])
    for i,(c,s,a,k,o) in enumerate(zip(P['c'],P['s'],P['a'],P['k'],P['o'])):
        rx,ry=3*s[0]*1200,3*s[1]*1200;x,y=c[0]*1200,c[1]*1200
        if o<.004:continue
        co,se=np.cos(a),np.sin(a);bx=np.hypot(rx*co,ry*se);by=np.hypot(rx*se,ry*co)
        if x+bx<0 or x-bx>1200 or y+by<0 or y-by>1200:continue
        h=hx(k);df+='<radialGradient id="%s%d">'%(pre,i)+''.join('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>'%(o3(q),h,o3(p*o)) for q,p in zip(Q,PERF))+'</radialGradient>'
        cu+='<ellipse rx="%s" ry="%s" transform="translate(%s %s) rotate(%s)" fill="url(#%s%d)"/>'%(n(rx),n(ry),n(x),n(y),n(np.degrees(a)%180),pre,i)
    return df,cu
def lee(f):return DATOS[f]
def degr(cols,t):
    t=np.clip(t,0,1)*(len(cols)-1);i=np.minimum(np.asarray(t).astype(int),len(cols)-2);f=(t-i)[...,None];f=f*f*(3-2*f);C=np.array([H(h) for h in cols]);return C[i]*(1-f)+C[i+1]*f
def lineal(id,cols,y0,y1,m=6):
    k=(len(cols)-1)*m+1;return '<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="%s" y2="%s">'%(id,n(y0),n(y1))+''.join('<stop offset="%s" stop-color="%s"/>'%(o3(t),hx(degr(cols,np.array(t)))) for t in np.linspace(0,1,k))+'</linearGradient>'
def lomas(cielo,yc,L,luz=.10,antes='',defs=''):
    df=lineal('c',cielo,0,yc*1200)+defs;cu='<path fill="url(#c)" d="M-9-9h1218v1218H-9z"/>'+antes
    for i,(alto,amp,fr,fase,ha,hb,pend) in enumerate(L):
        x=np.linspace(-.03,1.03,27);l=alto+amp*np.sin(x*fr+fase)+amp*.45*np.sin(x*fr*2.3+fase*1.7)+pend*(x-.5)
        r=ruta([(a*1200,b*1200) for a,b in zip(x,l)]);f=r+'V1230H-40z'
        df+='<path id="r%d" d="%s"/>'%(i,r)+lineal('l%d'%i,[ha,hb],alto*1200,(alto+.42)*1200)+'<clipPath id="k%d"><path d="%s"/></clipPath>'%(i,f)
        # sombra sobre la de atrás, y filo de luz dentro de la propia
        # muchos trazos finísimos: la suma cae como una sombra continua, sin escalones
        tr=lambda col,mx,m,op:'<g fill="none" stroke="%s" stroke-opacity="%s">'%(col,o3(op))+''.join('<use href="#r%d" stroke-width="%s"/>'%(i,n(-np.log((k+.5)/m)*mx)) for k in range(m))+'</g>'
        cu+=tr('#000',120,34,.0052)+'<path fill="url(#l%d)" d="%s"/>'%(i,f)+'<g clip-path="url(#k%d)">%s</g>'%(i,tr('#fff',44,22,luz/22*1.05))
    return hoja(df,cu)
S={}
for i in (1,2,3,4,5,6,7,8,9,11,12,13,14,15,16,17,18,19,20):f='f%02d'%i;S[f]=hoja(*manchas(lee(f),'a'))
# Cordillera (la loma del fondo se esconde tras la siguiente)
R[0]=[(a,b+(10 if a>150 else 0)) for a,b in R[0]]
df,cu=manchas(lee('f10-0'),'a')
for z,p in enumerate(R,1):
    a,b=manchas(lee('f10-%d'%z),'bcdefg'[z-1]);df+=a+'<clipPath id="k%d"><path d="%sV1230H-20%sz"/></clipPath>'%(z,ruta(p),'V-20' if z==1 else '');cu+='<g clip-path="url(#k%d)">%s</g>'%(z,b)
S['f10']=hoja(df,cu)
S['f21']=lomas(['#F9D9B0','#FBE9CF'],.45,[(.36,.035,5.2,.4,'#F2BE86','#EBA565',.06),(.50,.045,4.3,2.1,'#E9A266','#D98549',-.10),(.64,.05,3.6,4.0,'#DB8A50','#BE6535',.12),(.80,.05,4.1,5.5,'#C06C3C','#8F4526',-.08)])
S['f22']=lomas(['#BFE8F5','#EAF8FA'],.4,[(.34,.022,7.5,.2,'#8FD3EA','#5DB7DC',.02),(.47,.028,6.4,1.9,'#57B0DA','#3390C8',-.04),(.60,.032,5.6,3.5,'#2F88C2','#1F6AAE',.05),(.74,.034,5.0,5.2,'#1E66A8','#124A86',-.05),(.88,.03,5.8,.9,'#124881','#0B2F5C',.03)])
# bosque en niebla
df=lineal('c',['#DCE8E6','#F4EFE2','#E4EAE2'],0,720);cu='<path fill="url(#c)" d="M-9-9h1218v1218H-9z"/>'
for k,(alto,h1,h2,paso,sd) in enumerate(((.40,'#B4CBC6','#D5E1DC',.035,1),(.53,'#84A8A0','#B3CAC2',.047,2),(.67,'#4E7C74','#85A89E',.062,3),(.84,'#1F4A45','#3E6B62',.082,4))):
    r=np.random.default_rng(sd);d='';p=-.03;perf=lambda q:alto+.025*np.sin(q*5+sd)
    while p<1.05:
        h=paso*r.uniform(2.0,3.8);w=h*.21;b=perf(p);t=b-h;lado=[]
        m=6
        for j in range(1,m+1): # ramas: cada una sale y vuelve un poco hacia el tronco
            yy=t+h*j/m*1.12;ww=w*(j/m)**.92;lado.append((ww,yy));j<m and lado.append((ww*.72,yy-h*.012))
        P=[(p,t)]+[(p+a,c) for a,c in lado]+[(p+w,1.03),(p-w,1.03)]+[(p-a,c) for a,c in lado[::-1]]
        d+='M'+'L'.join('%s %s'%(n(a*1200),n(c*1200)) for a,c in P)+'z';p+=paso*r.uniform(.45,.95)
    X=np.linspace(-.03,1.03,16);d+=ruta([(a*1200,(perf(a)-paso*1.2)*1200) for a in X])+'V1230H-40z'
    df+=lineal('l%d'%k,[h1,h2],(alto-paso*3)*1200,(alto+.32)*1200);cu+='<path fill="url(#l%d)" d="%s"/>'%(k,d)
S['f23']=hoja(df,cu)
# noche con luna
r=np.random.default_rng(3);est=''.join('<circle cx="%s" cy="%s" r="%s" opacity="%s"/>'%(n(a),n(b),n(c),o3(o)) for a,b,c,o in zip(r.uniform(0,1200,210),r.uniform(0,690,210),r.choice([.8,1,1.3,1.8],210,p=[.4,.35,.18,.07]),r.uniform(.3,.95,210)))
gl='<radialGradient id="g">'+''.join('<stop offset="%s" stop-color="#8FA0E8" stop-opacity="%s"/>'%(o3(q),o3(.45*np.exp(-(q*2.6)**2)*(1-q**4))) for q in np.linspace(0,1,12))+'</radialGradient>'
S['f24']=lomas(['#070B24','#15204F','#3A3F85','#7A5C9E'],.72,[(.62,.03,6,1.0,'#3A3270','#2A2558',.05),(.74,.035,5,3.0,'#231F4E','#171536',-.07),(.87,.03,4.4,5.1,'#121030','#090818',.05)],luz=.05,defs=gl,antes='<g fill="#fff">'+est+'</g><circle cx="864" cy="264" r="593" fill="url(#g)"/><circle cx="864" cy="264" r="74" fill="#FFF6DF"/>')
for f,t in S.items():(AQUI.parent.parent/'c17/fondos'/(f+'.svg')).write_text(t)
print({f:round(len(t)/1024,1) for f,t in sorted(S.items())})
