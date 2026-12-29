#!/usr/bin/env python3
"""PC1 y PC2: busca con Stockfish todas las jugadas que resuelven igual cada ejercicio, además de la del libro, y las guarda en
   pc1-otras.js y pc2-otras.js. En cada turno de quien resuelve se acepta otra jugada si
     · da mate forzado y el libro también (hasta dos jugadas más largo), o
     · el libro no da mate, pero la posición queda ganada (+2 o más) y no pierde más de tres décimas de peón frente a la del libro.
   Cada candidata se repasa con más tiempo. Los mates directos los acepta la app sola (daMate, en pc-tablero.js).
   Uso: python3 tools/soluciones.py RUTA_DE_STOCKFISH [1|2]   (sigue donde se quedó: tools/soluciones-N.jsonl)"""
import json,os,subprocess,sys
from multiprocessing import Pool
import chess,chess.engine
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
def ejercicios(n):return json.loads(subprocess.run(['node','-e',"global.window=global;eval(require('fs').readFileSync('pc%d-ejercicios.js','utf8'));console.log(JSON.stringify(PC_EJERCICIOS.map(p=>[p.n,p.fen,p.u,p.v])))"%n],cwd=R,capture_output=True,text=True,check=True).stdout)
MOTOR=None
def abre(ruta):
    global MOTOR;MOTOR=chess.engine.SimpleEngine.popen_uci(ruta);MOTOR.configure({'Hash':64})
def vale(x,l):
    """x: la jugada · l: la del libro"""
    M,N=x.mate(),l.mate()
    if N and N>0:return bool(M and 0<M<=N+2)
    if M and M>0:return True
    a,b=x.score(mate_score=100000),l.score(mate_score=100000);return a>=200 and a>=b-30
def mira(p):
    n,fen,u,v=p;b=chess.Board(fen);o={}
    if v==0:return n,o
    for i,j in enumerate(u):
        m=chess.Move.from_uci(j)
        if i%2==0:
            punto=lambda mv,k:MOTOR.analyse(b,chess.engine.Limit(nodes=k),root_moves=[mv])['score'].pov(b.turn)
            r=MOTOR.analyse(b,chess.engine.Limit(nodes=160000),multipv=5);c=[(x['pv'][0],x['score'].pov(b.turn)) for x in r]
            l=dict(c).get(m) or punto(m,60000);C=[x for x,s in c if (x.from_square,x.to_square)!=(m.from_square,m.to_square) and vale(s,l)]
            if C:
                l=punto(m,350000);C=[x for x in C if vale(punto(x,350000),l)]
                if C:o[str(i)]=[x.uci() for x in C]
        b.push(m)
    return n,o
if __name__=='__main__':
    if len(sys.argv)<2:sys.exit(__doc__)
    for n in ([int(sys.argv[2])] if len(sys.argv)>2 else [1,2]):
        d=os.path.join(R,'tools','soluciones-%d.jsonl'%n);H={}
        if os.path.exists(d):H={x[0]:x[1] for x in map(json.loads,open(d))}
        E=[p for p in ejercicios(n) if p[0] not in H]
        with open(d,'a') as f,Pool(os.cpu_count(),abre,(sys.argv[1],)) as g:
            for k,(q,o) in enumerate(g.imap_unordered(mira,E)):
                H[q]=o;f.write(json.dumps([q,o])+'\n');f.flush()
                if k%100==0:print('PC%d: %d de %d'%(n,k,len(E)),flush=True)
        J={k:v for k,v in sorted(H.items()) if v}
        open(os.path.join(R,'pc%d-otras.js'%n),'w').write('/* PC%d · otras jugadas que también resuelven (lo arma tools/soluciones.py; no se edita a mano): ejercicio → turno → jugadas */\nwindow.PC_OTRAS=%s;\n'%(n,json.dumps(J,separators=(',',':'))))
        print('PC%d: %d ejercicios con más de una solución'%(n,len(J)),flush=True)
    print('FIN')
