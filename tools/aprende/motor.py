#!/usr/bin/env python3
"""Pasa Stockfish por todas las jugadas de las lecciones de Aprende (demostraciones y ejemplos) y avisa si quien aprende
   pierde ventaja, deja pasar un mate o el rival contesta algo que no debía. Los errores a propósito se marcan con brilla:0.
   Uso: python3 tools/aprende/motor.py RUTA_DE_STOCKFISH [ID ...]"""
import json,os,subprocess,sys
from multiprocessing import Pool
import chess,chess.engine
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
JS="global.window=global;const fs=require('fs');for(let i=1;i<=6;i++)eval(fs.readFileSync('aa-lecciones-n'+i+'.js','utf8'));process.stdout.write(JSON.stringify(AA_LECCIONES));"
def casos(ids):
    L=json.loads(subprocess.run(['node','-e',JS],cwd=R,capture_output=True,text=True,check=True).stdout);C=[]
    for id,l in L.items():
        if ids and id not in ids:continue
        h=l['observa'][0].get('orient') or l['descubre'].get('orient') or l['descubre']['fen'].split()[1];b=chess.Board(l['descubre']['fen'])
        for i,p in enumerate(l['observa']):
            if p.get('fen'):b=chess.Board(p['fen'])
            if p.get('jugada'):C.append((id,'demostración %d'%(i+1),b.fen(),p['jugada'],h,p.get('brilla')));b.push_uci(p['jugada'])
        for k,t in [(k,l.get(k)) for k in('practica','hazlo','comprueba')]+[('extra %d'%(i+1),t) for i,t in enumerate(l.get('extra') or [])]:
            if t and t.get('linea') and t.get('tipo') not in('casilla','diagonal'):
                b=chess.Board(t['fen']);h=t.get('orient') or t['fen'].split()[1]
                for i,u in enumerate(t['linea']):C.append((id,'%s %d'%(k,i+1),b.fen(),u,h,None));b.push_uci(u)
    return C
def mira(a):
    motor,ch=a;e=chess.engine.SimpleEngine.popen_uci(motor);o=[];tope=lambda x:max(-1500,min(1500,x));lim=chess.engine.Limit(nodes=350000)
    for id,k,fen,u,h,br in ch:
        b=chess.Board(fen);m=chess.Move.from_uci(u);r=e.analyse(b,lim);s0=r['score'].pov(b.turn).score(mate_score=10000)
        s1=e.analyse(b,lim,root_moves=[m])['score'].pov(b.turn).score(mate_score=10000);mia=b.turn==(h=='w');d=tope(s0)-tope(s1)
        if br!=0 and ((mia and (d>=90 or (s0>9990 and s1<9000))) or (not mia and d>=150 and s0>-600)):
            o.append('%s · %s · %s: %s (mejor %s; de %d a %d) · %s'%('APRENDE' if mia else 'RIVAL',id,k,b.san(m),b.san(r['pv'][0]),s0,s1,fen))
    e.quit();return o
if __name__=='__main__':
    if len(sys.argv)<2:sys.exit(__doc__)
    C=casos(sys.argv[2:]);n=40
    with Pool(os.cpu_count()) as p:A=[x for r in p.imap(mira,[(sys.argv[1],C[i:i+n]) for i in range(0,len(C),n)]) for x in r]
    print('\n'.join(sorted(A)));print(len(C),'jugadas ·',len(A),'para mirar')
