"""Dibuja los 36 fondos en SVG (c17/fondos/fNN.svg): se ven nítidos en cualquier pantalla.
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
# ---------- los doce de paisaje y papel ----------
def suave(id,col,op=1,m=12,k=4.5):return '<radialGradient id="%s">'%id+''.join('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>'%(o3(q),col,o3(op*np.exp(-k*q*q)*(1-q**4))) for q in np.linspace(0,1,m))+'</radialGradient>'
def mancha(b,L):
    """b: color de base; L: (x, y, ancho, alto, giro, color, fuerza)"""
    return dict(b=H(b),c=[l[:2] for l in L],s=[(l[2]/3,l[3]/3) for l in L],a=[np.radians(l[4]) for l in L],k=[H(l[5]) for l in L],o=[l[6] for l in L])
def estrellas(sd,m,y1,op=(.3,.95)):
    r=np.random.default_rng(sd);return '<g fill="#fff">'+''.join('<circle cx="%s" cy="%s" r="%s" opacity="%s"/>'%(n(a),n(b),n(c),o3(o)) for a,b,c,o in zip(r.uniform(0,1200,m),r.uniform(0,y1,m),r.choice([.8,1,1.3,1.9],m,p=[.4,.35,.18,.07]),r.uniform(*op,m)))+'</g>'
def cresta(sd,alto,amp,rug=.55,nivel=6,x0=-.04,x1=1.04,picos=None):
    """perfil de montaña: se parte cada tramo y se mueve el punto medio"""
    r=np.random.default_rng(sd);P=picos or [(x0,alto),(.5,alto-amp*.4),(x1,alto)];a=amp
    for _ in range(nivel):
        N=[]
        for p,q in zip(P,P[1:]):N+=[p,((p[0]+q[0])/2+(q[0]-p[0])*r.uniform(-.12,.12),(p[1]+q[1])/2+a*r.uniform(-.5,.5))]
        P=N+[P[-1]];a*=rug
    return [(a*1200,b*1200) for a,b in P]
poli=lambda P:'M'+'L'.join('%s %s'%(n(a),n(b)) for a,b in P)
# Alba y Nubes
S['f25']=hoja(*manchas(mancha('#FBEFE6',[(.1,.05,.75,.5,0,'#FAD3D8',.9),(.85,.12,.7,.5,20,'#FCE7B8',.9),(.5,.5,.7,.3,-12,'#F9D9E6',.8),(.05,.7,.7,.45,15,'#CFE0F8',.95),(.95,.75,.75,.5,-20,'#DCD2F6',.95),(.5,1.05,.8,.35,0,'#BFD9F7',.9)]),'a'))
r=np.random.default_rng(11);df=lineal('c',['#7FBCF0','#A9D4F7','#DDEFFC'],0,1200)+suave('g','#FFFFFF',.75);cu='<path fill="url(#c)" d="M-9-9h1218v1218H-9z"/><circle cx="640" cy="260" r="620" fill="url(#g)"/>'
for k,(x,y,w,op) in enumerate(((700,150,250,.5),(180,250,300,.6),(1040,330,330,.7),(480,430,300,.6),(860,600,420,.85),(130,660,420,.85),(560,850,520,.95),(1090,930,460,1),(150,1060,560,1))):
    P=[];q=0
    while q<w:c=1-(2*q/w-1)**2;R_=w*(.055+.125*c*r.uniform(.72,1.15));P.append((x-w/2+q,y-R_*.35-w*.06*c,R_));q+=R_*r.uniform(.75,1.05)
    t=min(p[1]-p[2] for p in P);d=''.join('M%s %sa%s %s 0 1 1 %s 0a%s %s 0 1 1 %s 0'%(n(i-R_),n(j),n(R_),n(R_),n(2*R_),n(R_),n(R_),n(-2*R_)) for i,j,R_ in P)+'M%s %sh%sa%s %s 0 0 1 0 %sh%sa%s %s 0 0 1 0 %sz'%(n(x-w/2),n(y-w*.055),n(w),n(w*.055),n(w*.055),n(w*.11),n(-w),n(w*.055),n(w*.055),n(-w*.11))
    df+=lineal('n%d'%k,['#FFFFFF','#FFFFFF','#D3E7F8'],t,y+w*.055)+'<clipPath id="k%d"><path d="M-9-9h1218V%sH-9z"/></clipPath>'%(k,n(y+w*.055))
    cu+='<g clip-path="url(#k%d)" opacity="%s"><path fill="url(#n%d)" d="%s"/></g>'%(k,o3(op),k,d)
S['f26']=hoja(df,cu)
# Nevada: sierras con nieve, cada una más cerca
df=lineal('c',['#CFE3F5','#EAF3FA','#FBF3EE'],0,620);cu='<path fill="url(#c)" d="M-9-9h1218v1218H-9z"/>'
for k,(sd,alto,amp,c1,c2,so) in enumerate(((4,.40,.15,'#D3E1F0','#DCE8F3','#9DB8D6'),(9,.55,.20,'#E2ECF7','#B4CBE2','#7496C0'),(21,.76,.20,'#DDE9F5','#8FB0D2','#466D9A'))):
    q=np.random.default_rng(sd);X=np.linspace(-.06,1.06,6+k%2);pk=[(x+q.uniform(-.03,.03) if 0<i<len(X)-1 else x,alto-(amp*q.uniform(.55,1) if i%2 else -amp*q.uniform(.0,.35))) for i,x in enumerate(X)]
    P=cresta(sd+50,alto,.055,.52,5,picos=pk);f=poli(P)+'V1230H-90z'
    df+=lineal('l%d'%k,[c1,c1,c2],(alto-amp)*1200,(alto+.30)*1200)+'<clipPath id="k%d"><path d="%s"/></clipPath>'%(k,f)+'<linearGradient id="s%d" x1="0" x2="0" y1="0" y2="1"><stop stop-color="%s" stop-opacity=".95"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient>'%(k,so,so)
    # laderas en sombra: de cada cumbre hacia la derecha
    som='';E=lambda q:(q[0]*1200,q[1]*1200)
    for i in range(1,len(pk)-1,2):
        a_,b_=P.index(E(pk[i])),P.index(E(pk[i+1]));z_=P.index(E(pk[i-1]));w=P[b_][0]-P[a_][0];al=max(P[b_][1]-P[a_][1],60);bajo=P[b_][1]+al*.9
        lomo=[(P[a_][0]+w*u,P[a_][1]+al*v) for u,v in ((.10,.16),(.02,.30),(.17,.47),(.07,.63),(.26,.86),(.17,1.05),(.46,1.62))]
        som+='<path fill="url(#s%d)" d="%sL%s %sL%s %s'%(k,poli(P[a_:b_+1]),n(P[b_][0]-w*.13),n(P[b_][1]+al*.22),n(P[b_][0]-w*.20),n(P[b_][1]+al*.40))+''.join('L%s %s'%(n(x),n(y)) for x,y in lomo[::-1])+'z"/>'
        W=P[a_][0]-P[z_][0]
        for u,v,g_ in ((.16,.30,.5),(.34,.52,.55),(.55,.78,.5)):
            x,y=P[a_][0]-W*u,P[a_][1]+al*v;som+='<path fill="url(#s%d)" opacity=".45" d="M%s %sL%s %sL%s %sL%s %sz"/>'%(k,n(x),n(y),n(x+W*.10),n(y+al*g_*.45),n(x+W*.03),n(y+al*g_*.55),n(x+W*.06),n(y+al*g_))
    cu+='<path fill="url(#l%d)" d="%s"/><g clip-path="url(#k%d)">%s</g>'%(k,f,k,som)
S['f27']=hoja(df,cu)
S['f28']=lomas(['#BFE3F2','#E6F4EC','#FBF6DC'],.42,[(.37,.03,5.0,.8,'#B9DDB4','#93C795',.05),(.49,.04,4.4,2.6,'#93CB86','#66AF6C',-.08),(.62,.045,3.9,4.4,'#69B163','#3F8F52',.09),(.77,.045,4.3,.2,'#3F8C4C','#256B40',-.07),(.90,.03,5.2,2.0,'#24653B','#144A2E',.04)],defs=suave('g','#FFF3B8',.95),antes='<circle cx="700" cy="330" r="430" fill="url(#g)"/>')
S['f29']=lomas(['#FFF6F1','#FDEBE4'],.3,[(.20,.045,4.6,.3,'#FBDDD6','#FBDDD6',.10),(.34,.05,4.2,2.2,'#F6C6C8','#F6C6C8',-.12),(.49,.05,3.8,4.1,'#E0B1D0','#E0B1D0',.12),(.64,.05,4.3,5.8,'#B7A3DA','#B7A3DA',-.10),(.79,.045,4.0,1.2,'#8D97DB','#8D97DB',.09),(.92,.03,4.4,3.0,'#6483CC','#6483CC',-.04)],luz=.22)
# Arcos
df='';cu='<path fill="#F1F0EA" d="M-9-9h1218v1218H-9z"/>'
def arcos(x,y,R,cols):
    s='';
    for q,c in zip(R,cols):s+='<g fill="#1E3040">'+''.join('<circle cx="%s" cy="%s" r="%s" opacity=".008"/>'%(x,y+5,n(q+26*(1-j/14))) for j in range(14))+'</g><circle cx="%s" cy="%s" r="%s" fill="%s"/>'%(x,y,q,c)
    return s
cu+=arcos(930,190,(300,235,170,105),('#DCE6E6','#C3D6D8','#F3D9D3','#E9B7AE'))+arcos(190,620,(330,262,194,126),('#E3E6F1','#C8CFE6','#A5B0D6','#7F8CC0'))+arcos(690,1130,(560,455,350,245,140),('#DDE9E2','#B7D3C6','#85B3A5','#F0C9BF','#3F6F74'))
S['f30']=hoja(df,cu)
# Ocaso en el mar
r=np.random.default_rng(8);df=lineal('c',['#4A3B7C','#9A5490','#E27A7C','#FBB276','#FFE0A0'],0,700)+lineal('m',['#E98F78','#8E4F85','#33305F','#1B1F45'],700,1210)+suave('g','#FFF0B8',.9);cu='<path fill="url(#c)" d="M-9-9h1218v712H-9z"/><circle cx="600" cy="610" r="470" fill="url(#g)"/><circle cx="600" cy="610" r="112" fill="#FFF3CF"/><path fill="url(#m)" d="M-9 700h1218v512H-9z"/><g fill="#FFE3A6">'
for j in range(46):
    t=(j/45)**1.5;y=704+t*480;w=(95+150*t)*r.uniform(.35,1);h=1.6+7*t;x=600+r.uniform(-1,1)*(30+90*t);cu+='<ellipse cx="%s" cy="%s" rx="%s" ry="%s" opacity="%s"/>'%(n(x),n(y),n(w),n(h),o3(.75*(1-t)**1.2+.05))
cu+='</g><g fill="#fff">'
for j in range(60):
    t=r.uniform(0,1)**1.4;cu+='<ellipse cx="%s" cy="%s" rx="%s" ry="%s" opacity="%s"/>'%(n(r.uniform(0,1200)),n(706+t*490),n(20+90*t*r.uniform(.4,1)),n(.8+2.4*t),o3(r.uniform(.04,.13)))
S['f31']=hoja(df,cu+'</g>')
# Boreal: cortinas de luz sobre pinos
def pinos(sd,alto,paso,amp=.02):
    r=np.random.default_rng(sd);d='';p=-.03;perf=lambda q:alto+amp*np.sin(q*5+sd)
    while p<1.05:
        h=paso*r.uniform(1.8,3.6);w=h*.2;b=perf(p);t=b-h;lado=[]
        for j in range(1,7):
            yy=t+h*j/6*1.12;ww=w*(j/6)**.92;lado.append((ww,yy));j<6 and lado.append((ww*.62,yy-h*.012))
        P=[(p,t)]+[(p+a,c) for a,c in lado]+[(p+w,1.03),(p-w,1.03)]+[(p-a,c) for a,c in lado[::-1]]
        d+='M'+'L'.join('%s %s'%(n(a*1200),n(c*1200)) for a,c in P)+'z';p+=paso*r.uniform(.4,.85)
    return d+ruta([(a*1200,(perf(a)-paso*.9)*1200) for a in np.linspace(-.03,1.03,16)])+'V1230H-40z'
r=np.random.default_rng(5);df=lineal('c',['#040A1C','#0A1E3A','#12424F','#1D6660'],0,1000);cu='<path fill="url(#c)" d="M-9-9h1218v1218H-9z"/>'+estrellas(6,190,800)
for k,(y,al,am,fa,co,op) in enumerate(((.34,.25,.10,.4,'#7C6BE0',.16),(.47,.30,.09,2.0,'#3FE0A0',.22),(.62,.24,.07,4.2,'#6CF0C0',.17))):
    df+=suave('u%d'%k,co,1,12,3.4);m=92
    for j in range(m):
        x=j/(m-1)*1.16-.08;yy=y+am*np.sin(x*5.6+fa)+am*.4*np.sin(x*13+fa*2);f=.35+.65*(.5+.5*np.sin(x*21+fa*3))*(.6+.4*np.sin(x*47+fa));h=al*(.75+.45*np.sin(x*9+fa)**2)
        cu+='<ellipse cx="%s" cy="%s" rx="%s" ry="%s" opacity="%s" fill="url(#u%d)"/>'%(n(x*1200),n((yy-h*.35)*1200),n(34+16*np.sin(j*1.7)),n(h*1200),o3(op*max(f,.12)),k)
cu+='<path fill="#0C2B33" d="%s"/><path fill="#041318" d="%s"/>'%(pinos(3,.86,.05),pinos(7,.97,.075))
S['f32']=hoja(df,cu)
# Volcán
df=lineal('c',['#140A14','#3A1220','#7E2323','#D3512B'],0,900)+suave('g','#FFB259',.95)+suave('h','#FF6A2C',.8)+lineal('v',['#3B1418','#1C0A10','#10070C'],470,1100)+'<linearGradient id="f" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#FFD98A"/><stop offset=".45" stop-color="#FF7A2E"/><stop offset="1" stop-color="#C22A17" stop-opacity="0"/></linearGradient>'
cu='<path fill="url(#c)" d="M-9-9h1218v1218H-9z"/>'+estrellas(9,90,430,(.15,.6))+'<ellipse cx="610" cy="500" rx="560" ry="400" fill="url(#h)"/><ellipse cx="610" cy="475" rx="230" ry="190" fill="url(#g)"/>'
z=[(-40,1010),(120,930),(270,815),(400,690),(480,585),(535,500),(560,492),(610,505),(655,490),(685,502),(740,590),(830,705),(960,825),(1090,915),(1240,985)]
r=np.random.default_rng(2);Z=[]
for a,b in zip(z,z[1:]):Z+=[a]+[(a[0]+(b[0]-a[0])*t+r.uniform(-3,3),a[1]+(b[1]-a[1])*t+r.uniform(-5,5)) for t in (.25,.5,.75)]
cu+='<path fill="url(#v)" d="%sV1230H-40z"/>'%poli(Z+[z[-1]])
for p in ([(600,502),(606,560),(588,625),(612,700),(596,790),(630,880),(622,990)],[(636,497),(660,565),(700,640),(712,720),(770,810),(800,900)],[(566,494),(540,570),(500,640),(488,720),(430,800)]):
    s=ruta(p);cu+='<g fill="none" stroke-linecap="round">'+''.join('<path d="%s" stroke="#FF5A1F" stroke-opacity=".045" stroke-width="%s"/>'%(s,w) for w in (60,48,38,29,21,15))+'<path d="%s" stroke="url(#f)" stroke-width="7"/></g>'%s
r=np.random.default_rng(12)
cu+='<g fill="#FFC27A">'+''.join('<circle cx="%s" cy="%s" r="%s" opacity="%s"/>'%(n(610+a*(480-b)*.62),n(b),n(c),o3(o)) for a,b,c,o in zip(r.normal(0,.5,70),r.uniform(150,480,70),r.uniform(.9,3,70),r.uniform(.25,.9,70)))+'</g>'
cu+='<path fill="#0B0509" d="%sV1230H-50z"/>'%poli(cresta(31,.93,.05,.55,6))
S['f33']=hoja(df,cu)
# Galaxia
G=[(.5,.52,1.0,.30,-38,'#3B2A86',.9),(.38,.62,.55,.20,-38,'#8A3FB5',.75),(.66,.38,.55,.17,-38,'#C24F9E',.65),(.52,.50,.34,.10,-38,'#F6B4C6',.62),(.80,.25,.38,.16,-38,'#4C62D8',.6),(.20,.78,.42,.17,-38,'#2C7FC0',.6),(.47,.60,.30,.05,-34,'#0A0720',.5),(.63,.43,.26,.04,-42,'#0A0720',.45),(.95,.9,.5,.4,0,'#10204F',.8),(.05,.1,.5,.4,0,'#1A1147',.8)]
a,b=manchas(mancha('#070618',G),'a');r=np.random.default_rng(14);t=r.uniform(-.75,.75,420);e=r.normal(0,.085,420);w=np.radians(-38)
B=''.join('<circle cx="%s" cy="%s" r="%s" opacity="%s"/>'%(n(x*1200),n(y*1200),n(q),o3(o)) for x,y,q,o in zip(.5+t*np.cos(w)-e*np.sin(w),.52+t*np.sin(w)+e*np.cos(w),r.uniform(.6,1.7,420),r.uniform(.2,.85,420)) if -.01<x<1.01 and -.01<y<1.01)
S['f34']=hoja(a+suave('g','#CFE0FF',.9),b+'<g fill="#fff">'+B+'</g>'+estrellas(15,260,1200)+''.join('<circle cx="%d" cy="%d" r="%d" fill="url(#g)"/><circle cx="%d" cy="%d" r="%s" fill="#fff"/>'%(x,y,q,x,y,n(q*.13)) for x,y,q in ((430,250,26),(820,640,20),(690,960,24),(330,840,16),(930,330,17),(560,120,14))))
# Ciudad al anochecer
r=np.random.default_rng(17);df=lineal('c',['#121A42','#3B3273','#8A4C8B','#E58A8E','#FBC79A'],0,980);cu='<path fill="url(#c)" d="M-9-9h1218v1218H-9z"/>'+estrellas(18,110,420,(.2,.7))
for k,(base,h0,h1,c1,c2,wm) in enumerate(((.62,.03,.20,'#7A4B8C','#B8708F',46),(.72,.05,.26,'#3F2F68','#6B4379',58),(.86,.05,.28,'#1A1A40','#241D47',76))):
    df+=lineal('l%d'%k,[c1,c2],(base-h1)*1200,(base+.25)*1200);x=-20;d='';v=''
    while x<1220:
        w=wm*r.uniform(.65,1.35);h=r.uniform(h0,h1)*r.uniform(.6,1);y=(base-h)*1200;t=r.integers(0,5)
        d+='M%s 1230V%s'%(n(x),n(y))+('h%s'%n(w) if t>2 else 'l%s %sl%s %s'%(n(w/2),n(-w*.35),n(w/2),n(w*.35)) if t==2 else 'h%sv%sh%sv%sh%s'%(n(w*.25),n(-w*.3),n(w*.5),n(w*.3),n(w*.25)) if t==1 else 'h%sv%sh3v%sh%s'%(n(w*.5-1.5),n(-w*.8),n(w*.8),n(w*.5-1.5)))+'V1230z'
        if k:
            a=6+2*k;b=a*1.25;c=int((w-a)//(a*1.9));mx=(w-(c*a*1.9-a*.9))/2
            for yy in np.arange(y+a*1.6,1200,b*2):
                for j in range(c):
                    if r.random()<(.20 if k==1 else .26)*(1-.35*(yy/1200)):v+='M%s %sh%sv%sh%sz'%(n(x+mx+j*a*1.9),n(yy),n(a),n(b),n(-a))
        x+=w+r.uniform(-1,wm*.12)
    cu+='<path fill="url(#l%d)" d="%s"/>'%(k,d)+('<path fill="#FFD58C" opacity="%s" d="%s"/>'%((.55,.85)[k-1],v) if v else '')
S['f35']=hoja(df,cu)
# Hojas
r=np.random.default_rng(26);df=lineal('c',['#0B2A22','#082019'],0,1200);cu='<path fill="url(#c)" d="M-9-9h1218v1218H-9z"/>'
T=[('#0F3B2E','#14493A'),('#14503C','#1B614A'),('#1B6549','#237A58'),('#2A8560','#1F6E51')]
hj='M0 0C70 -60 105 -190 82 -310C66 -390 30 -440 0 -480C-30 -440 -66 -390 -82 -310C-105 -190 -70 -60 0 0z';md='M0 0C62 -60 105 -190 82 -310C66 -390 30 -440 0 -480z'
nv=''.join('M0 %dQ%d %d %d %d'%(-y,s*w*.5,-y-18,s*w,-y-62) for y,w in ((60,56),(120,78),(180,88),(240,84),(300,72),(355,50)) for s in (1,-1))
for i,(a,b) in enumerate(T):df+='<linearGradient id="h%d" x1="0" x2="0" y1="1" y2="0"><stop stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'%(i,a,b)
df+='<path id="H" d="%s"/><path id="M" d="%s"/><path id="N" fill="none" stroke="#BFEBD0" stroke-opacity=".16" stroke-width="2" stroke-linecap="round" d="M0 0V-470%s"/>'%(hj,md,nv)
for i,(m,e0,e1) in enumerate(((34,.8,1.15),(30,.75,1.1),(20,.7,1.0),(9,.6,.85))):
    for j in range(m):
        g_=(j+r.uniform(.1,.9))/m*360;ra=r.uniform(.30,.80 if i>1 else .92)*1200*(1 if i<2 else 1.05);x=600+ra*np.cos(np.radians(g_));y=600+ra*np.sin(np.radians(g_));giro=g_-90+r.uniform(-48,48);e=r.uniform(e0,e1)
        cu+='<g transform="translate(%s %s) rotate(%s) scale(%s)"><use href="#H" fill="none" stroke="#02110C" stroke-opacity=".10" stroke-width="26"/><use href="#H" fill="none" stroke="#02110C" stroke-opacity=".16" stroke-width="12"/><use href="#H" fill="url(#h%d)"/><use href="#M" fill="#fff" fill-opacity=".045"/><use href="#N"/></g>'%(n(x),n(y),n(giro%360),('%.2f'%e),i)
S['f36']=hoja(df,cu)
for f,t in S.items():(AQUI.parent.parent/'c17/fondos'/(f+'.svg')).write_text(t)
print({f:round(len(t)/1024,1) for f,t in sorted(S.items())})
