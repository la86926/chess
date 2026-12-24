#!/usr/bin/env python3
"""Mide con Stockfish las jugadas «¿Y si…?» escritas a mano que el análisis no traía. Uso: evaluar.py [ruta de stockfish]"""
import json,os,sys,chess,chess.engine
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import generar as g
f=os.path.join(g.A,'alternativas.json');o=json.load(open(f)) if os.path.exists(f) else {}
E=chess.engine.SimpleEngine.popen_uci(sys.argv[1] if len(sys.argv)>1 else '/usr/games/stockfish')
for n,h in g.manual().items():
    if 'a' not in h: continue
    u=g.leer(g.EJ[n]['fen'],h['a'].split('|')[0])[0];r=g.R[n]
    if any(l[1] and l[1][0]==u for l in r['A']) or f'{n}:{u}' in o: continue
    b=chess.Board(g.EJ[n]['fen']);c=b.turn;b.push(chess.Move.from_uci(u))
    s=E.analyse(b,chess.engine.Limit(time=1.5))['score'].white().score(mate_score=10000);o[f'{n}:{u}']=s if c else -s
    m=g.alternativa(g.EJ[n],r,chess.Board(g.EJ[n]['fen']))[1];print(n,u,m,o[f'{n}:{u}'])
E.quit();json.dump(o,open(f,'w'),indent=0)
