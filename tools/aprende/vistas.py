#!/usr/bin/env python3
"""Arma aa-vistas.js, los textos de «se aprende viendo» de Aprende Ajedrez, con lo escrito en tools/aprende/vistas/nX.txt.
   #N1-001 · D idea inicial · C resumen (si falta, el de la lección) · p, h, c, e0… = ejemplos (practica, hazlo, comprueba, extra) antes de la jugada · «p>» después.
   Si falta «p>», vale el texto «bien» de la lección sin la felicitación. Uso: python3 tools/aprende/vistas.py"""
import json,re,pathlib,sys
D=pathlib.Path(__file__).parent;V={};mal=[]
for i in range(1,7):
    k=None
    for n,l in enumerate((D/'vistas'/f'n{i}.txt').read_text(encoding='utf-8').split('\n'),1):
        if not l.strip():continue
        if l[0]=='#':k=l[1:].strip();mal+=[k+' repetida'] if k in V else [];V[k]={};continue
        m=re.match(r'(D|C|p|h|c|e\d+)(>?) (.+)$',l)
        if not m or m[1]+m[2] in V[k]:mal.append(f'n{i}:{n} {l}');continue
        V[k][m[1]+m[2]]=m[3].strip()
        if '¿' in l:mal.append(f'n{i}:{n} lleva una pregunta')
        if len(re.sub(r'\*\*','',m[3]))>118:mal.append(f'n{i}:{n} largo ({len(m[3])})')
if mal:print('\n'.join(mal));sys.exit(1)
s='/* Aprende Ajedrez · textos de las escenas que se ven (lo arma tools/aprende/vistas.py; no se edita a mano) */\nwindow.AA_VISTAS='+json.dumps(V,ensure_ascii=False,separators=(',',':')).replace('},"N','},\n"N')+';\n'
(D.parent.parent/'aa-vistas.js').write_text(s,encoding='utf-8');print(len(V),'lecciones ·',round(len(s)/1024),'KB')
