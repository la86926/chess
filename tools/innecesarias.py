#!/usr/bin/env python3
"""Busca jugadas innecesarias: el bando que gana da un rodeo teniendo una jugada más directa (un mate más corto o bastante más ventaja).
   Mira Aprende, los ejercicios de PC1 y PC2 que acaban en mate, y las líneas de Aperturas (las de Estructuras: tools/estructuras/validar.py --motor).
   Las partidas históricas no se miran: son como se jugaron. Uso: python3 tools/innecesarias.py RUTA_DE_STOCKFISH"""
import json,os,re,subprocess,sys
from multiprocessing import Pool
import chess,chess.engine
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'));sys.path.insert(0,R+'/tools/aprende')
import motor
def node(js):return json.loads(subprocess.run(['node','-e',"global.window=global;const fs=require('fs'),lee=f=>(0,eval)(fs.readFileSync(f,'utf8'));"+js],cwd=R,capture_output=True,text=True,check=True).stdout)
def casos():
    C=[('Aprende '+id,k,fen,u) for id,k,fen,u,h,br in motor.casos([]) if br!=0 and (fen.split()[1]==h)]
    malos={id+' '+k for id,k in node("for(let i=1;i<=6;i++)lee('aa-lecciones-n'+i+'.js');const o=[];for(const id in AA_LECCIONES)[['practica',AA_LECCIONES[id].practica],['hazlo',AA_LECCIONES[id].hazlo],['comprueba',AA_LECCIONES[id].comprueba]].concat((AA_LECCIONES[id].extra||[]).map((x,i)=>['extra '+(i+1),x])).forEach(([k,t])=>{if(t&&t.error!==undefined)o.push([id,k]);});console.log(JSON.stringify(o))")}
    C=[c for c in C if not any((c[0][8:]+' '+c[1]).startswith(m+' ') for m in malos)]
    for n in(1,2):
        for p in node("lee('pc%d-ejercicios.js');console.log(JSON.stringify(PC_EJERCICIOS.map(p=>[p.n,p.fen,p.u,p.v])))"%n):
            if p[3]==0:continue
            b=chess.Board(p[1]);T=[]
            for i,u in enumerate(p[2]):
                if i%2==0:T.append(('PC%d n.º %d'%(n,p[0]),'jugada %d'%(i//2+1),b.fen(),u))
                b.push_uci(u)
            if b.is_checkmate():C+=T
    return C
def lineas():
    """cada jugada de las líneas de Aperturas"""
    C=[]
    for s,f,v in(('Aperturas','aperturas-datos.js','APERTURAS'),):
        def busca(o,donde,fen):
            if isinstance(o,dict):
                fen=o.get('fen',fen);donde=donde+[str(o.get('id') or o.get('n') or o.get('t') or '')]
                for k,x in o.items():busca(x,donde,fen)
            elif isinstance(o,list):
                for x in o:busca(x,donde,fen)
            elif isinstance(o,str) and '|' in o and '\n' in o.strip():
                b=chess.Board(fen) if fen else chess.Board()
                for i,r in enumerate(o.strip().split('\n')):
                    j=r.split('|')[0].strip();x=re.sub('[!?]+$','',j)
                    try:m=b.parse_san(x)
                    except Exception:return
                    if '?' not in j:C.append((s+' '+' '.join(filter(None,donde))[:60],'jugada %d'%(i+1),b.fen(),m.uci()))
                    b.push(m)
        busca(node("lee('%s');console.log(JSON.stringify(window.%s))"%(f,v)),[],None)
    return C
def mira(a):
    ruta,ch=a;e=chess.engine.SimpleEngine.popen_uci(ruta);o=[];lim=chess.engine.Limit(nodes=150000);tope=lambda x:max(-900,min(900,x))
    for d,k,fen,u in ch:
        b=chess.Board(fen);m=chess.Move.from_uci(u);r=e.analyse(b,lim);s=r['score'].pov(b.turn)
        if r['pv'][0]==m:continue
        z=e.analyse(b,lim,root_moves=[m])['score'].pov(b.turn);M,N=s.mate(),z.mate()
        if M and M>0:
            if not(N and 0<N<=M):o.append(f"{d} · {k}: {b.san(m)} ({'mate en %d'%N if N else z}) y había mate en {M} con {b.san(r['pv'][0])} · {fen}")
        elif tope(s.score(mate_score=10000))-tope(z.score(mate_score=10000))>=120:o.append(f"{d} · {k}: {b.san(m)} ({z.score(mate_score=10000)}) y era mejor {b.san(r['pv'][0])} ({s.score(mate_score=10000)}) · {fen}")
    e.quit();return o
if __name__=='__main__':
    if len(sys.argv)<2:sys.exit(__doc__)
    C=casos();L=lineas();print(len(C),'jugadas de Aprende, PC1 y PC2 ·',len(L),'de Aperturas',flush=True);C+=L;n=60
    with Pool(os.cpu_count()) as p:
        t=0
        for r in p.imap(mira,[(sys.argv[1],C[i:i+n]) for i in range(0,len(C),n)]):
            for x in r:t+=1;print(x,flush=True)
    print(t,'para mirar\nFIN')
