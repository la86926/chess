#!/usr/bin/env python3
"""Comprueba las explicaciones de PC1 contra el tablero: jugadas legales, una frase por jugada y cada pieza
nombrada en su sitio. Uso: python3 tools/pc1/validar.py"""
import json,re,sys,os,chess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import generar as g
T={'peón':1,'peones':1,'caballo':2,'caballos':2,'alfil':3,'alfiles':3,'torre':4,'torres':4,'dama':5,'damas':5,'rey':6}
def piezas(tx):
    for m in re.finditer(r'\b('+'|'.join(sorted(T,key=len,reverse=True))+r')(?: (?:blanc|negr)[oa]s?)? (?:de|en|del) ((?:[a-h][1-8](?:, | y (?:de |en )?| e )?)+)',tx):
        for q in re.findall(r'[a-h][1-8]',m.group(2)): yield T[m.group(1)],q,m.group(0)
def main():
    t=open(os.path.join(g.RAIZ,'pc1-explica-datos.js'),encoding='utf8').read()
    D=json.loads(re.search(r"JSON\.parse\('(.*)'\);",t,re.S).group(1).replace("\\'","'").replace('\\\\','\\'))
    mal=[]
    for n,x in g.EJ.items():
        d=D.get(str(n))
        if not d:
            if '--parcial' not in sys.argv: mal.append((n,'sin explicación'))
            continue
        b=chess.Board(x['fen'])
        try:
            L,z=g.tablas(b,x['u']);P=[p for p,_ in L]+[z];O=[p for p,_ in g.tablas(b,d['a'][0])[0]]+[g.tablas(b,d['a'][0])[1]] if 'a' in d else []
        except ValueError as e: mal.append((n,str(e)));continue
        if len(d['k'])!=len(x['u']): mal.append((n,'frases',len(d['k']),len(x['u'])))
        for k,tx,pos in [('p',d['p'],[b]),('j',d['k'][0],P[:2])]+[(i+1,k,P[i:i+2]) for i,k in enumerate(d['k'][1:],1)]+([('a',d['a'][1],O)] if O else []):
            for p,q,fr in piezas(tx):
                if not any(v.piece_type_at(chess.parse_square(q))==p for v in pos): mal.append((n,k,'no está: '+fr))
            if re.search(r'  |\.\.|\s[.,]| a el | de el |undefined|None',tx) or not tx.strip(): mal.append((n,k,'redacción',tx))
        if len(d['t'])>62: mal.append((n,'título largo',d['t']))
    for m in mal: print('✗',*m)
    print(len(D),'explicaciones\nRESULTADO:','TODO CORRECTO' if not mal else f'{len(mal)} fallos');sys.exit(1 if mal else 0)
if __name__=='__main__': main()
