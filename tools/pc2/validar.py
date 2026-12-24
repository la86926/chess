#!/usr/bin/env python3
"""Comprueba las explicaciones de PC2 contra el tablero: que cada pieza nombrada esté donde se dice,
que las jugadas sean legales y que no falte ninguna. Uso: python3 tools/pc2/validar.py"""
import json,re,sys,os,chess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import generar as g
T={'peón':1,'peones':1,'caballo':2,'caballos':2,'alfil':3,'alfiles':3,'torre':4,'torres':4,'dama':5,'damas':5,'rey':6}
def tras(b,us):
    o=[b.copy(stack=False)];b=b.copy(stack=False)
    for u in us:
        m=chess.Move.from_uci(u)
        if m not in b.legal_moves: raise ValueError('ilegal '+u)
        b.push(m);o.append(b.copy(stack=False))
    return o
def piezas(tx):
    for m in re.finditer(r'\b('+'|'.join(sorted(T,key=len,reverse=True))+r')(?: (?:blanc|negr)[oa]s?)? (?:de|en|del) ((?:[a-h][1-8](?:, | y (?:de |en )?| e )?)+)',tx):
        for q in re.findall(r'[a-h][1-8]',m.group(2)): yield T[m.group(1)],q,m.group(0)
def main():
    t=open(os.path.join(g.RAIZ,'pc2-explica-datos.js'),encoding='utf8').read()
    D=json.loads(re.search(r"JSON\.parse\('(.*)'\);",t,re.S).group(1).replace("\\'","'").replace('\\\\','\\'))
    M=g.manual();mal=[]
    for n,x in g.EJ.items():
        d=D.get(str(n))
        if not d: mal.append((n,'sin explicación'));continue
        b=chess.Board(x['fen'])
        try: L=tras(b,d.get('l') or x['u']);O=tras(b,d['a'][0]) if 'a' in d else None
        except ValueError as e: mal.append((n,str(e)));continue
        for k,pos in (('p',[b]),('j',L if n not in M else L[:2]),('s',L),('a',(O or [])+[b])):
            tx=d.get(k) if k!='a' else (d['a'][1] if O else None)
            if not tx: continue
            for p,q,fr in piezas(tx):
                if not any(z.piece_type_at(chess.parse_square(q))==p for z in pos): mal.append((n,k,'no está: '+fr))
            if re.search(r'  |\.\.|\s[.,]| a el | de el |undefined|None',tx): mal.append((n,k,'redacción',tx))
        if len(d['t'])>62: mal.append((n,'título largo',d['t']))
    for m in mal: print('✗',*m)
    print(f"{len(D)} explicaciones, {len(M)} escritas una por una")
    print('RESULTADO:','TODO CORRECTO' if not mal else f'{len(mal)} fallos');sys.exit(1 if mal else 0)
if __name__=='__main__': main()
