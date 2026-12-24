#!/usr/bin/env python3
"""Elige las posiciones del reto diario (pc-reto.js): ejercicios de PC1 con una sola solución clara.
   Condiciones: Stockfish coincide con el libro, la segunda mejor jugada es mucho peor, se gana y la línea
   tiene entre 2 y 5 jugadas propias. El orden está mezclado y no se repite hasta agotar la lista."""
import os,re,random,sys
AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
import generar as g
ok=[]
for n,x in g.EJ.items():
    r=g.R.get(n)
    if not r or len(r['A'])<2 or x['v']==0 or x.get('alt') or n in (11,132): continue
    yo=x['o']=='w';ev=[g.rel(a[0],yo) for a in r['A']]
    mias=(len(x['u'])+1)//2
    if r['A'][0][1][0]!=x['u'][0] or ev[0]<250 or ev[0]-ev[1]<200 or not 2<=mias<=5: continue
    if x['lv']=='A': continue
    ok.append(n)
random.Random(17).shuffle(ok)
R=os.path.join(AQUI,'..','..','pc-reto.js');t=open(R,encoding='utf8').read()
t=re.sub(r'(var LISTA=\[)[^\]]*(\])',lambda m:m[1]+','.join(map(str,ok))+m[2],t)
open(R,'w',encoding='utf8').write(t);print(len(ok),'posiciones para el reto')
